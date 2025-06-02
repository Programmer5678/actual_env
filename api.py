from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel
from typing import List
import psycopg2
from db_lifecycle import open_db, finish_db
from handle_views import get_ids_from_view, change_ids_in_excel, add_ids_in_excel, remove_ids_in_excel
from excel_to_json import update_database

app = FastAPI()
@app.post("/", response_model= )
def api_update_database():
    update_database()