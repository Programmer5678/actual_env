
# run_error_excel_test_with_different_files --> this function runs tests for errors because the files arent the regular file1 file2 file3 rather corrupt, extra, missing etc.
import os
from typing import Callable
from tests.create_temp_files_context_managers import create_temp_file
from tests.conftest import ContextForTests
from tests.create_temp_files_context_managers import create_temp_excel_files_based_on_all_sheets
from fastapi import status


def run_error_excel_test_with_different_files(
    context_for_tests_local: ContextForTests,
    setup_func: Callable[[str], None],
    expected_status: int,
    expected_error: str,
):
    with create_temp_excel_files_based_on_all_sheets(
        context_for_tests_local.all_sheets_fixture,
        context_for_tests_local.file_version_dir_tests,
        context_for_tests_local.mytb_df
    ):
        setup_func(context_for_tests_local.file_version_dir_tests)

        response = context_for_tests_local.client.put("/update_db")
        assert response.status_code == expected_status
        assert response.json()["error"] == expected_error



# test_no_excel_files --> just a put request and make sure we get file mismatch because files are expected in dir before run
def test_no_excel_files(context_for_tests_local: ContextForTests):
    response = context_for_tests_local.client.put("/update_db")
    assert response.status_code == status.HTTP_424_FAILED_DEPENDENCY
    assert response.json()["error"] == "FileMismatchError"


# test_corrupt_excel_files --> writes gibberish to excel file
def test_corrupt_excel_files(context_for_tests_local: ContextForTests):
    def overwrite_file_with_garbage(dir_path: str):
        file_path = f"{dir_path}/file1.xlsx"
        with open(file_path, "wb") as f:
            f.write(b"This is not a valid Excel file.")

    run_error_excel_test_with_different_files(
        context_for_tests_local,
        overwrite_file_with_garbage,
        status.HTTP_424_FAILED_DEPENDENCY,
        "InvalidExcelFormatError",
    )


# test_corrupt_excel_files2 --> cuts out most of the excel file
def test_corrupt_excel_files2(context_for_tests_local: ContextForTests):
    def setup(dir_path: str):
        data = None
        file_path = dir_path + "/file1.xlsx"
        with open(file_path, "rb") as f:
            data = f.read()
        with open(file_path, "wb") as f:
            f.write(data[:50])  # Write only part of the file

    run_error_excel_test_with_different_files(
        context_for_tests_local,
        setup,
        status.HTTP_424_FAILED_DEPENDENCY,
        "InvalidExcelFormatError",
    )


# test_missing_excel_files --> removes file1
def test_missing_excel_files(context_for_tests_local: ContextForTests):
    def setup(dir_path: str):
        file_path = dir_path + "/file1.xlsx"
        if os.path.exists(file_path):
            os.remove(file_path)

    run_error_excel_test_with_different_files(
        context_for_tests_local,
        setup,
        status.HTTP_424_FAILED_DEPENDENCY,
        "FileMismatchError",
    )


# test_additional_excel_files --> copies file1 to new temp file file4(temp = will be deleted after test - context manager)
def test_additional_excel_files(context_for_tests_local: ContextForTests):
    with create_temp_excel_files_based_on_all_sheets(
        context_for_tests_local.all_sheets_fixture,
        context_for_tests_local.file_version_dir_tests,
        context_for_tests_local.mytb_df,
    ):
        file_path1 = context_for_tests_local.file_version_dir_tests + "/file1.xlsx"
        data = None
        with open(file_path1, "rb") as f:
            data = f.read()

        with create_temp_file("file4", context_for_tests_local.file_version_dir_tests) as file_path4:
            with open(file_path4, "wb") as f:
                f.write(data)  # Copy file1 to file4

            response = context_for_tests_local.client.put("/update_db")

            assert response.status_code == status.HTTP_424_FAILED_DEPENDENCY
            assert response.json()["error"] == "FileMismatchError"