import logging
from sqlite3 import Connection

from domain.models import Patient

logger = logging.getLogger(__name__)


def create_table_patient(connection: Connection):
    cur = connection.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS patients(
            id INTEGER PRIMARY KEY, 
            fio TEXT,
            birthday TEXT,
            gender INTEGER
        );
    """)

def insert_patient(connection: Connection, patient: Patient):
    stmt = """
        INSERT INTO patients (fio, birthday, gender)
        VALUES (?, ?, ?)
    """
    connection.execute(
        stmt,
        (patient.name, patient.birthday, patient.gender),
    )
    connection.commit()

def get_all_patients(connection: Connection) -> list[Patient]:
    stmt = """
        SELECT fio, birthday, gender FROM patients; 
    """
    patients = []
    cur = connection.execute(stmt)
    for values in cur.fetchall():
        patients.append(Patient(*values))
    return patients

def create_table_record(connection: Connection):
    cur = connection.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS records(
            id INTEGER PRIMARY KEY,
            filename TEXT,
            patient_id INTEGER
        );
    """)

def init_db(conn):
    create_table_patient(conn)
    create_table_record(conn)

def test_insert_patient(conn: Connection):
    p = Patient(
        name="Andrey", gender="1", age=26, birthday="17 aug 2000", bmi=40
    )
    # insert_patient(conn, patient=p)
    logger.debug("Patient=%s", get_all_patients(connection=conn))