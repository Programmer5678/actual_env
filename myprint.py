import pandas as pd
import argparse

parser = argparse.ArgumentParser(description="help message")
parser.add_argument("files", nargs="+", help="files you want to print")

args = parser.parse_args()


for excel_file in args.files:

    sheets = pd.read_excel(excel_file, sheet_name=None, dtype=str)

    for sheet_name , df in sheets.items():
        print(f"File: {excel_file} \n Sheet: {sheet_name}\n {df}")