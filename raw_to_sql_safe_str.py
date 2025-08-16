import base64
from contextlib import contextmanager
from multiprocessing import dummy
import re
from unidecode import unidecode
from psycopg import sql

from backend.db.db_lifecycle import finish_db, open_db


# 1. Check if a string is SQL-safe
def is_sql_safe(s):
    return re.fullmatch(r'[a-zA-Z0-9_]+', s) is not None

# 2. Base64url encode/decode
def utf8_to_base64url(s):
    b64 = base64.urlsafe_b64encode(s.encode('utf-8')).decode('ascii')
    return b64.rstrip('=')

def base64url_to_utf8(s):
    padding = '=' * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + padding).decode('utf-8')


def unidecode_with_underscores(s):
    words = s.split()
    result_words = []
    for word in words:
        result_words.append(unidecode(word))
    return '_'.join(result_words)

# 3. Transliterate to ASCII
def transliterate_to_ascii(s):
    print(s.split())
    ascii_s = unidecode_with_underscores(s).replace('-', '_')
    return re.sub(r'[^a-zA-Z0-9_]', '', ascii_s)

# 4. Encode: original → SQL-safe string with transliteration + base64
def encode_to_sql_safe(s):

    if s == "id":
        return s

    translit = transliterate_to_ascii(s)
    b64 = utf8_to_base64url(s)
    return f"{translit}_xxx_{b64}"

# 5. Decode: SQL-safe string → original UTF-8
def decode_sql_safe(s):

    print("decoding ", s)

    if s == "id":
        return s

    parts = s.rsplit('_xxx_', 1)
    if len(parts) != 2:
        raise ValueError(f"Not a valid encoded string: {s}")
    
    return base64url_to_utf8(parts[1])

# 6. Debug helper
def debug_translation(s):
    encoded = encode_to_sql_safe(s)
    decoded = decode_sql_safe(encoded)
    return {
        "original": s,
        "encoded": encoded,
        "decoded": decoded,
        "is_encoded_sql_safe": is_sql_safe(encoded)
    }


















from collections import namedtuple

#This is result of a cursor execute on view. the column names must be decoded on any call to fetchall/fetchone / description.
# so instead of using the cursor directly - use this class which wraps the fetchone , fetchall and descirption of a cursor object
class DecodedCursorResult:
    def __init__(self, cursor):
        self._cur = cursor

        # decode column names immediately


        self.description = None if cur.description == None else [decode_sql_safe(desc.name) for desc in cursor.description]
        self.rowcount = cursor.rowcount

    def get_namedtuple_class(self):

        return namedtuple('ROW', self.description)


    def fetchall(self):
        rows = self._cur.fetchall()
        return [
            self.get_namedtuple_class() (*row)
            for row in rows
        ]

    def fetchone(self):
        row = self._cur.fetchone()
        if row is None:
            return None
        return self.get_namedtuple_class() (*row)

















# this is how we mark that string need sql encoding inside execute_with_encoding. 
def mark_sql_needs_encoding(s):
    return "NEED_ENCODING_START" + s + "NEED_ENCODING_END"


# NEED_ENCODING_START
#    (capture: everything inside, up until first NEED_ENCODING_END) --> this replacd by encoded string
# NEED_ENCODING_END
def replace_marked_sql_with_encoded(sql_str):
    pattern = re.compile(r"NEED_ENCODING_START((?:(?!NEED_ENCODING_END).)*)NEED_ENCODING_END")
    return pattern.sub(lambda m: encode_to_sql_safe(m.group(1)) , sql_str) 
#m.group(1) means not entire string rather result of first capturing group - in this case the only capturing group is the text following
# NEED_ENCODING_START and before NEED_ENCODING_END


# execute with strings marked using mark_sql_needs_encoding replaced by sql sfe encoded.
# return  wrapper to cursor which returns decoded columns in description, fetchone, fetchall for total seperation of concerns 
def execute_with_encoding(cur, query, params=None):
    """
    Wrapper around cursor.execute that preprocesses SQL query.
    Replaces any NEED_ENCODING_START...NEED_ENCODING_END blocks
    with an encoded-safe version.
    Handles both plain strings and psycopg.sql.SQL objects.
    """
    # Convert sql.SQL to string if needed
    try:
        query_str = query.as_string(cur.connection) # not safest for sql injection but irrelavent to our project. 
        #we use sql.SQL stuff just for parsing - so no worries here!
    except AttributeError:
        query_str = query  # fallback if it’s already a string

    # Replace marked regions with encoded content
    safe_query = replace_marked_sql_with_encoded(query_str)

    cur.execute(safe_query, params) # the core - execute

    return DecodedCursorResult(cur)

    







    

# @contextmanager
# def get_cur():
#     conn = cur =None
    
#     try:
#         (conn, cur) = open_db("cdb")
#         yield cur
#         conn.commit()
#     finally:
#         finish_db(conn, cur)


# with get_cur() as cur:

#     execute_with_encoding(
#         cur,
#         sql.SQL(
#             "INSERT INTO {table} VALUES (FLOOR(RANDOM() * 1000 + 1)::INT, 'val1', 'val2')"
#         ).format(
#             table=sql.Identifier(mark_sql_needs_encoding("dummy"))
#         )
#     )

#     cur.execute('select * from "dummy_xxx_ZHVtbXk"')
#     print(cur.fetchall())

#     query = sql.SQL("SELECT * from {table}").format(table=sql.Identifier( mark_sql_needs_encoding("dummy")) )

#     decoded_cur = execute_with_encoding(cur, query)
#     print( decoded_cur.description,  decoded_cur.fetchall() )

# with get_cur() as cur:


#     table_name = "dummy"
#     col1 = "dummy_col1"
#     col2 = "dummy_col2"


#     # # Step 1: Create table
#     # create_query = sql.SQL(
#     #     "CREATE TABLE {table} ({c1} INT primary key, {c2} VARCHAR(100) )"
#     # ).format(
#     #     table=sql.Identifier(mark_sql_needs_encoding(table_name)),
#     #     c1=sql.Identifier( mark_sql_needs_encoding(col1) ),
#     #     c2=sql.Identifier( mark_sql_needs_encoding(col2) )
#     # )

#     # execute_with_encoding(cur, create_query)


#     # # Step 2: Insert dummy data
#     # insert_query = sql.SQL(
#     #     "INSERT INTO {table} ({c1}, {c2}) VALUES (%s, %s)"
#     # ).format(
#     #     table=sql.Identifier(mark_sql_needs_encoding(table_name)),
#     #     c1=sql.Identifier( mark_sql_needs_encoding(col1) ),
#     #     c2=sql.Identifier( mark_sql_needs_encoding(col2) )
#     # )

#     # execute_with_encoding(cur, insert_query, (42, "hello"))

#     # 1️⃣ Build the SQL object and format it
#     query = sql.SQL("SELECT * FROM {table}").format(
#         table=sql.Identifier( mark_sql_needs_encoding(table_name) )
#     )

#     # 2️⃣ Execute the query
#     execute_with_encoding(cur, query)

#     # 3️⃣ Fetch results
#     print(cur.fetchall())

