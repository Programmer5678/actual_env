import pandas as pd
import argparse

parser = argparse.ArgumentParser(description="Lock a file using msvcrt.locking")
parser.add_argument("filepath", help="Path to the file to lock")
args = parser.parse_args()

sheets_data = {
    "view1": {
        'id': [3, 1],
        'col11': ['nein', 'modified here!'],
        'col12': ['col12 row 3', 'שינוי'],
        'col13': ['ליאורה', 'samuel'],
        'ערבוש': ['אללה הוא', 'mcmahone'],
        'jude' : ['jewish', 'jewish']
    },
    "viewtest": {
        'id': [1],
        'col11': ['modified here!'],
        'col12': ['שינוי']
    }
}

# sheets_data = {
#     "view1": {
#         'id': [3, 1],
#         'col11': ['nein', 'modified yet again!'],
#         'col12': ['col12 row 3', 'שינוי'],
#         'col13': ['ליאורה', 'samuel'],
#         'ערבוש': ['אללה הוא', 'mcmahone']
#     },
#     "viewtest": {
#         'id': [1],
#         'col11': ['modified here!'],
#         'col12': ['שינוי']
#     }
# }



# Step 2: Convert each to DataFrame
sheet_dfs = {sheet_name: pd.DataFrame(data) for sheet_name, data in sheets_data.items()}

# Step 3: Write to Excel with multiple sheets
with pd.ExcelWriter(args.filepath, engine='openpyxl') as writer:
    for sheet_name, df in sheet_dfs.items():
        df.to_excel(writer, sheet_name=sheet_name, index=False)

