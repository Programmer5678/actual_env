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

    # print("decoding ", s)

    if s == "id":
        return s

    parts = s.rsplit('_xxx_', 1)
    if len(parts) != 2:
        raise ValueError(f"Not a valid encoded string: {s}")
    
    return base64url_to_utf8(parts[1])


def is_encoded_string(s):
    return isinstance(s, str) and "_xxx_" in s

def decode_sql_safe_if_encoded(s):

    try:
        return decode_sql_safe(s) if is_encoded_string(s) else s
    except:
        raise Exception(f"failed decode {s}")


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


a = "רמת מומחיות עיסוק"
b = encode_to_sql_safe(a)
c = decode_sql_safe(b)

print(f"a : {a}, b: {b}, c: {c}")






