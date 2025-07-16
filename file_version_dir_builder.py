import pandas as pd



sheets_data = {
    "view1": {
        'id': [3, 1],
        'col11': ['nein', 'modified here!'],
        'col12': ['col12 row 3', 'שינוי'],
        'col13': ['ליאורה', 'samuel'],
        'ערבוש': ['אללה הוא', 'mcmahone']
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
#         'col11': ['nein', 'modified here!'],
#         'col12': ['col12 row 3', 'שינוי'],
#         'col13': ['ליאורה', 'samuel'],
#         'ערבוש': ['אללה הוא', 'mcmahone']
#     },
#     "viewtest": {
#         'id': [100000],
#         'col11': ['modified herjsjkdskjdse!'],
#         'col12': ['שsdjksdkjdsינוי']
#     }
# }

# Step 2: Convert each to DataFrame
sheet_dfs = {sheet_name: pd.DataFrame(data) for sheet_name, data in sheets_data.items()}

# Step 3: Write to Excel with multiple sheets
with pd.ExcelWriter("file_version_dir/myfile.xlsx", engine='openpyxl') as writer:
    for sheet_name, df in sheet_dfs.items():
        df.to_excel(writer, sheet_name=sheet_name, index=False)

