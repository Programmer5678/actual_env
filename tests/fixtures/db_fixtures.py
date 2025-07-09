import pytest
from psycopg import sql
from backend.db.db_view_metadata_changes import create_view

from .misc_fixtures import mytb_df
from .view_fixtures import view1, view2, view3, view4

# Function to create mytb table with dynamic columns
def create_mytb_table(cursor, col_names):
    """
    Creates the table 'mytb' with columns id (PK) and col1 to col8 as VARCHAR(100).
    """

    # Create SQL fragment: "col_name" VARCHAR(100) for each non-primary-key column
    varchar_columns_sql = sql.SQL(", ").join(
        sql.Identifier(col_name) + sql.SQL(" VARCHAR(100) DEFAULT '' ")
        for col_name in col_names[1:]  # Skip the primary key
    )

    # Build full CREATE TABLE query with dynamic columns
    create_table_sql = sql.SQL("""
        CREATE TABLE mytb (
            {primary_key} INT PRIMARY KEY,
            {other_columns}
        )
    """).format(
        primary_key=sql.Identifier(col_names[0]),
        other_columns=varchar_columns_sql
    )

    cursor.execute(create_table_sql)

# Function to insert sample data into mytb
def insert_sample_data_into_mytb(cursor, mytb_df):
    """
    Inserts 8 rows into 'mytb'.
    Each column col1 to col8 gets a string like 'colX id N' where N is the row id.
    """
    for row_id in range(8):
        cursor.execute(
            sql.SQL(
            """
            INSERT INTO mytb
            VALUES ( %s, %s, %s, %s, %s, %s, %s, %s, %s )
            """),
            list(mytb_df.iloc[row_id])
        )





@pytest.fixture(scope="session")
def cursor_with_created_mytb(db_cursor, mytb_df):
    """
    Session-scoped fixture that:
    - Creates the 'mytb' table,
    - Inserts sample data,
    - Clears col5 for row with id=4,
    then yields the cursor for tests.
    """
    create_mytb_table(db_cursor, list(mytb_df.columns))
    insert_sample_data_into_mytb(db_cursor, mytb_df)
    yield db_cursor


@pytest.fixture(scope="session")
def cursor_with_created_view1(cursor_with_created_mytb, view1):
    create_view(cursor_with_created_mytb, view1)
    yield cursor_with_created_mytb


@pytest.fixture(scope="session")
def cursor_with_created_view2(cursor_with_created_mytb, view2):
    create_view(cursor_with_created_mytb, view2)
    yield cursor_with_created_mytb


@pytest.fixture(scope="session")
def cursor_with_created_view3(cursor_with_created_mytb, view3):
    create_view(cursor_with_created_mytb, view3)
    yield cursor_with_created_mytb


@pytest.fixture(scope="session")
def cursor_with_created_view4(cursor_with_created_mytb, view4):
    create_view(cursor_with_created_mytb, view4)
    yield cursor_with_created_mytb


@pytest.fixture(scope="session")
def cursor_with_all_views_session_scope(
    db_cursor,
    cursor_with_created_view1,
    cursor_with_created_view2,
    cursor_with_created_view3,
    cursor_with_created_view4
):

    yield db_cursor

@pytest.fixture
def cursor_with_all_views(cursor_with_all_views_session_scope):

    print("\n\n\nDebug info cursor_with_all_views - cursor_with_all_views_session_scope user defined tables:\n")
    cursor_with_all_views_session_scope.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        AND table_type = 'BASE TABLE'
    """)
    print(cursor_with_all_views_session_scope.fetchall())

    print("\ndone with debug stuff")


    try:
        cursor_with_all_views_session_scope.execute("savepoint sp")
        yield cursor_with_all_views_session_scope
    finally:
        cursor_with_all_views_session_scope.execute("rollback to savepoint sp")

        print("\n\n\nend Debug info cursor_with_all_views - cursor_with_all_views_session_scope user defined tables:\n")
        cursor_with_all_views_session_scope.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE'
        """)
        print(cursor_with_all_views_session_scope.fetchall())

        print("\ndone with debug stuff")
        


