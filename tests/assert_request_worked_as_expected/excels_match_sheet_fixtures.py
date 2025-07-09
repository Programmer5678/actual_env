from backend.files.legal_excel import does_dir_contain_files_as_expected
from backend.db.get_view_names_of_file_from_views_table import get_view_names_of_file_from_views_table
from backend.files.fn_to_excel_fn import file_name_to_excel_file_name
import pandas as pd
from backend.df.df_helpers import compare_dataframes_sorted




#assert the .excel_df --> the df from the excel = df from .sheet_df
def assert_sheet_fixture_df_equals_excel_df(sheet_fixture):

    excel_df = sheet_fixture.view_info.excel_df.sort_values(by='id')
    df_from_fixtures = sheet_fixture.sheet_df.sort_values(by='id')


    # print("excel_df: \n", excel_df, "\n\ndf_from_fixtures: \n", df_from_fixtures)
    assert compare_dataframes_sorted( excel_df, df_from_fixtures )


def assert_sheet_fixtures_match_excels_content(sheet_fixtures, file_version_dir_tests):

    """
    For each fixture:
    - Set file version directory
    - Extract and validate dataframe from Excel
    - Compare extracted dataframe with expected dataframe from backend.db
    """
    for sheet_fixture in sheet_fixtures:
        sheet_fixture.view_info.set_file_version_dir(file_version_dir_tests) #this is so i can extract the df
        sheet_fixture.view_info.extract_df_from_excel_then_validate() 
        #this line is super important! 
        
        assert_sheet_fixture_df_equals_excel_df(sheet_fixture)


def get_num_sheets_in_excel(file_name, dir):
    with pd.ExcelFile(file_name_to_excel_file_name(file_name, dir)) as ef:
        return len(ef.sheet_names)

def assert_num_sheets_in_file_is_consistent_in_both_excel_and_fixtures(sheet_fixture_list, file_name, file_version_dir_tests):
    #check per file because it is suffiecent for n_fixture == n_excel_sheets as weve already
    # checked we have same files,
    #whats left to check is sheets of file match fixtures
    n_sheet_fixture = len(sheet_fixture_list)
    # n_db = len(get_view_names_of_file_from_views_table(cursor, file_name))
    n_excel_sheets = get_num_sheets_in_excel(file_name, file_version_dir_tests)
    assert n_sheet_fixture == n_excel_sheets

# check:
# sheet_names match view_names
# sheet content matches view
def assert_sheet_fixture_and_excel_content_match(all_sheets_fixture, file_version_dir_tests):

    for file_name in all_sheets_fixture.get_all_file_names(): 

        sheet_fixture_list = all_sheets_fixture.get_sheets_of_file(file_name)

        print("file_name: ", file_name)

        assert_num_sheets_in_file_is_consistent_in_both_excel_and_fixtures(sheet_fixture_list, file_name, file_version_dir_tests)
        assert_sheet_fixtures_match_excels_content(sheet_fixture_list, file_version_dir_tests) 

def assert_directory_files_match(expected_files, directory_path):

    """Helper to assert directory contains expected files."""
    assert does_dir_contain_files_as_expected(expected_files, directory_path)["result"] 
    #this function is also used in the backend

#make sure both the file_names match the sheets fixtures AND the sheet fixture and excel content mathch
def assert_match_sheet_fixtures_files(all_sheets_fixture , file_version_dir_tests):

    # print("random place 6")
    # os.system(r'C:\Users\codya\programming\handle.exe C:\Users\codya\programming\actual_env\file_version_dir_tests\file3.xlsx')

    all_file_names_fixtures = all_sheets_fixture.get_all_file_names()  #the keys of sheet fixture dict are all

    # print("random place 7")
    # os.system(r'C:\Users\codya\programming\handle.exe C:\Users\codya\programming\actual_env\file_version_dir_tests\file3.xlsx')


    assert_directory_files_match(expected_files = all_file_names_fixtures, directory_path = file_version_dir_tests)

    # print("random place 8")
    # os.system(r'C:\Users\codya\programming\handle.exe C:\Users\codya\programming\actual_env\file_version_dir_tests\file3.xlsx')

    assert_sheet_fixture_and_excel_content_match(all_sheets_fixture, file_version_dir_tests)

    # print("random place 9")
    # os.system(r'C:\Users\codya\programming\handle.exe C:\Users\codya\programming\actual_env\file_version_dir_tests\file3.xlsx')