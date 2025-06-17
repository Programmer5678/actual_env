import pandas as pd
import argparse

parser = argparse.ArgumentParser(description="help message")
parser.add_argument("files", nargs="+", help="files you want to print")

args = parser.parse_args()


for excel_file in args.files:

    with pd.ExcelFile(excel_file) as ef:

        sheets = {name: ef.parse(name, dtype=str) for name in ef.sheet_names}

        for sheet_name , df in sheets.items():
            print(f"File: {excel_file} \n Sheet: {sheet_name}\n {df}")

   