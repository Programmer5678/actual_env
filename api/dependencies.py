from dataclasses import dataclass
from psycopg2.extensions import cursor as PsycopgCursor
from fastapi import Depends
from backend.db.db_lifecycle import open_db, finish_db

# Class to inject dependencies into the app during testing or runtime
# file_version_dir: path to the directory used for versioning files
# cur: PostgreSQL cursor to interact with the DB
# git_commit: flag indicating whether git commits should be performed (False for testing)
@dataclass
class Dependencies:
    file_version_dir: str
    cur: PsycopgCursor
    git_commit: bool  # Should be False during tests to avoid unintended commits
    sync_share_local: bool # Should i sync share folder( Z:... ) with local(like file_version_dir)

def get_db():
    conn = cur =None
    
    try:
        (conn, cur) = open_db("cdb")
        yield cur
        conn.commit()
    finally:
        finish_db(conn, cur)

def get_dependencies( cursor : PsycopgCursor = Depends(get_db) ):
    return Dependencies(file_version_dir="file_version_dir", cur=cursor, git_commit=True, sync_share_local=True)
