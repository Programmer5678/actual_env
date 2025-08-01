import os
import zipfile
import shutil
import tempfile
import xml.etree.ElementTree as ET
import argparse


# === Constants ===

DEFAULT_PASSWORD_HASH = "DA6F"  # Hash of "password"
EXCEL_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
ET.register_namespace('', EXCEL_NS)


# === Core Functions ===

def unzip_xlsx(src_xlsx: str, extract_dir: str):
    with zipfile.ZipFile(src_xlsx, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)


def patch_workbook_with_protection(workbook_path: str, password_hash: str):
    tree = ET.parse(workbook_path)
    root = tree.getroot()

    # Remove any existing protection
    for elem in root.findall(f"{{{EXCEL_NS}}}workbookProtection"):
        root.remove(elem)

    # Add new workbookProtection element
    protection = ET.Element("workbookProtection", {
        "workbookPassword": password_hash,
        "lockStructure": "1"
    })
    root.insert(0, protection)

    tree.write(workbook_path, encoding="UTF-8", xml_declaration=True)


def rezip_directory_to_xlsx(src_dir: str, output_path: str):
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for foldername, _, filenames in os.walk(src_dir):
            for filename in filenames:
                file_path = os.path.join(foldername, filename)
                arcname = os.path.relpath(file_path, src_dir)
                zipf.write(file_path, arcname)


def make_excel_read_only_in_place(xlsx_path: str, password_hash: str = DEFAULT_PASSWORD_HASH):
    """Modifies the given .xlsx file in place to make it read-only (password to modify)."""
    with tempfile.TemporaryDirectory() as temp_dir:
        unzip_xlsx(xlsx_path, temp_dir)
        workbook_path = os.path.join(temp_dir, "xl", "workbook.xml")
        patch_workbook_with_protection(workbook_path, password_hash)
        rezip_directory_to_xlsx(temp_dir, xlsx_path)  # overwrite same file


parser = argparse.ArgumentParser(description="Lock a file using msvcrt.locking")
parser.add_argument("filepath", help="Path to the file to lock")
args = parser.parse_args()

filepath = args.filepath # Replace with your target file
make_excel_read_only_in_place(filepath)
print(f"File '{filepath}' is now read-only (password to modify).")
