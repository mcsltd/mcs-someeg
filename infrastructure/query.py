from sqlite3 import Connection


def create_table_patient(connection: Connection):
    cur = connection.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS patients(
            id INTEGER, 
            fio TEXT,
            birthday TEXT,
            gender INTEGER
        );
    """)

def create_table_record(connection: Connection):
    cur = connection.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS records(
            id INTEGER,
            filename TEXT
        );
    """)

def init_db(conn):
    create_table_patient(conn)
    create_table_record(conn)