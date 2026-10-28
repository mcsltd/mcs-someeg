import sqlite3
from config import app_data

conn = sqlite3.connect(app_data.db_name)


