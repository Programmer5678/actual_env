# Convert DataFrame to JSON and store it as a string
json_string = df2.to_json(orient="records", lines=True)
print(json_string)