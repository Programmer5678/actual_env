import time

file_path = "file_version_dir/myfile.xlsx"
f = open(file_path, "r+")  # or "rb+" for binary
try:
    print("File is locked. Simulate Excel being open.")
    time.sleep(60000)  # Keep it open for 1 minute
finally:
    f.close()