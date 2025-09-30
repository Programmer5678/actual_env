
from collections import namedtuple
import re
import base64
from sql_safe_strings.sql_safe_strings_encode_decode import  decode_sql_safe_if_encoded, encode_to_sql_safe

#This is result of a cursor execute on view. the column names must be decoded on any call to fetchall/fetchone / description.
# so instead of using the cursor directly - use this class which wraps the fetchone , fetchall and descirption of a cursor object
class DecodedCursorResult:
    def __init__(self, cursor):
        self._cur = cursor

        # decode column names immediately


        self.description = (
            None if cursor.description is None
            else [(decode_sql_safe_if_encoded(desc[0]), *desc[1:]) for desc in cursor.description]
        )
        self.rowcount = cursor.rowcount

    # def get_namedtuple_class(self):
    #     decoded_col_names = [ desc[0] for desc in self.description ]
    #     return namedtuple('ROW', decoded_col_names )


    def fetchall(self):

        # return self._cur.fetchall()

        rows = self._cur.fetchall()
        return [ { decode_sql_safe_if_encoded(c) : decode_sql_safe_if_encoded(v) for c,v in row.items() }  for row in rows ]
        # return [
        #     self.get_namedtuple_class() ( *(decode_sql_safe_if_encoded(cell) for cell in row) )
        #     for row in rows
        # ]

    def fetchone(self):
        row = self._cur.fetchone()
        if row is None:
            return None
        
        return { decode_sql_safe_if_encoded(c) : decode_sql_safe_if_encoded(v) for c,v in row.items() } 
        # return self.get_namedtuple_class() ( *(decode_sql_safe_if_encoded(cell) for cell in row) )
    


# this is how we mark that string need sql encoding inside execute_with_encoding. 
def mark_sql_needs_encoding(s):
    return "NEED_ENCODING_START" + base64.b64encode( s.encode("utf-8") ).decode("utf-8") + "NEED_ENCODING_END"


# NEED_ENCODING_START
#    (capture: everything inside, up until first NEED_ENCODING_END) --> this replacd by encoded string
# NEED_ENCODING_END
def replace_marked_sql_with_encoded(sql_str):
    pattern = re.compile(r"NEED_ENCODING_START((?:(?!NEED_ENCODING_END).)*)NEED_ENCODING_END")
    return pattern.sub(lambda m: encode_to_sql_safe(  base64.b64decode(m.group(1)).decode("utf-8")   ) , sql_str) 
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
    if isinstance( query , str ):
        query_str = query
    else:
        query_str = query.as_string(cur.connection) # not safest for sql injection but irrelavent to our project. 


    # Replace marked regions with encoded content
    safe_query = replace_marked_sql_with_encoded(query_str)
    safe_params = [ replace_marked_sql_with_encoded(p) if isinstance(p, str) else p for p in params] if params else None

    cur.execute(safe_query, safe_params) # the core - execute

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

