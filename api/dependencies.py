from dataclasses import dataclass
from psycopg2.extensions import cursor as PsycopgCursor
from fastapi import Depends
from db_lifecycle import open_db, finish_db

@dataclass
class Dependencies:
    file_version_dir: str
    cur: PsycopgCursor
    git_commit : bool # should i commit?

def get_db():
    conn = cur =None
    
    try:
        (conn, cur) = open_db("cdb")
        yield cur
        conn.commit()
    finally:
        finish_db(conn, cur)


# def get_dependencies( cursor = Depends(get_db) ):
#     return ["hi", cursor]

def get_dependencies( cursor : PsycopgCursor = Depends(get_db) ):
    return Dependencies(file_version_dir="file_version_dir", cur=cursor, git_commit=True)

# because we use depends with the context amnager of get_dependencies the cur dependency 
# doesnt just define the cursor, rather also the cursor behaviour. 