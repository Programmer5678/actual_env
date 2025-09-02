from psycopg import sql
from backend.db.utils import get_df_from_cursor
from backend.df.df_helpers import compare_dataframes_sorted
from sql_safe_strings.sql_safe_strings_db_queries import execute_with_encoding, mark_sql_needs_encoding

#make sure that view name , file_name in the fixture is the same as it is the db - views table
def assert_match_sheet_fixture_file_name_and_db_file_name(cursor, view_info_fixture):
    cursor.execute("select file_name from views where name = %s", (view_info_fixture.name, ))
    r = cursor.fetchone()
    assert r and view_info_fixture.file_name == list(r.values())[0]

# get the views dataframe from the db
def get_view_df_from_db(cursor, view_name):

    decoded_cur = execute_with_encoding( cursor, sql.SQL("select * from {view_name} ").format(
        view_name = sql.Identifier(mark_sql_needs_encoding(view_name))
    ) ) 

    return get_df_from_cursor(decoded_cur)

# compare the df in the fixture with df in view with same naem from backend.db
def assert_match_df_sheet_fixture_db(cursor, sheet_fixture):

    df_from_db = get_view_df_from_db(cursor, sheet_fixture.view_info.name )
    df_from_fixture = sheet_fixture.sheet_df

    assert compare_dataframes_sorted(df_from_db, df_from_fixture )

def assert_match_content_sheet_fixtures_db(cursor, all_sheet_fixtures):

    for sheet_fixture in all_sheet_fixtures:

        assert_match_df_sheet_fixture_db(cursor, sheet_fixture)  
        assert_match_sheet_fixture_file_name_and_db_file_name(cursor, sheet_fixture.view_info )


#assert that number of views in db matches number of sheets passed in 
def assert_match_count_fixtures_db(cursor, all_sheet_fixtures):
    cursor.execute("select * from views")
    n_db = len(cursor.fetchall())
    n_fixture = len(all_sheet_fixtures)

    assert n_db == n_fixture


# assert the sheet fixtures match the db views
def assert_match_sheet_fixtures_db(cursor, all_sheet_fixtures):

    assert_match_content_sheet_fixtures_db(cursor, all_sheet_fixtures)
    assert_match_count_fixtures_db(cursor, all_sheet_fixtures)
