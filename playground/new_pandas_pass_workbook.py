from openpyxl import Workbook
import pandas as pd

wb = Workbook()
ws = wb.active

with pd.ExcelWriter("output.xlsx", engine="openpyxl", engine_kwargs={"workbook": wb}) as writer:
    writer.sheets = {ws.title: ws}
    # df.to_excel(writer, sheet_name=ws.title)
