from api.dependencies import Dependencies
from backend.db.db_lifecycle import open_db
from backend.services.update_database_request import update_database


def fake():
    (conn, cur) = open_db("cdb")
    d = Dependencies(file_version_dir="file_version_dir", cur = cur, git_commit=True)
    update_database( d )

fake()