import logging
from sqlite3 import Connection

from domain.models import Patient, RecordInfo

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
            dir_name TEXT NOT NULL UNIQUE,
            source_filename TEXT,
            patient_fio TEXT,
            patient_birthday TEXT,
            started_at TEXT,
            duration_sec REAL,
            created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
            updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
        );
    """)


def upsert_record(
    connection: Connection,
    *,
    dir_name: str,
    source_filename: str | None,
    patient: Patient,
    record_info: RecordInfo,
) -> None:
    stmt = """
        INSERT INTO records (
            dir_name,
            source_filename,
            patient_fio,
            patient_birthday,
            started_at,
            duration_sec
        )
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(dir_name) DO UPDATE SET
            source_filename = COALESCE(excluded.source_filename, records.source_filename),
            patient_fio = excluded.patient_fio,
            patient_birthday = excluded.patient_birthday,
            started_at = excluded.started_at,
            duration_sec = excluded.duration_sec,
            updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
    """
    birthday = patient.birthday.isoformat() if patient.birthday else None
    started_at = record_info.start_time.isoformat() if record_info.start_time else None
    duration_sec = record_info.duration.total_seconds() if record_info.duration else None
    connection.execute(
        stmt,
        (
            dir_name,
            source_filename,
            patient.name,
            birthday,
            started_at,
            duration_sec,
        ),
    )
    connection.commit()


def get_all_records(connection: Connection) -> dict[str, dict]:
    """ получение всех записей из базы данных """
    cur = connection.execute(
        """
        SELECT dir_name, source_filename, patient_fio, patient_birthday, started_at, duration_sec
        FROM records
        ORDER BY dir_name ASC
        """
    )
    rows: dict[str, dict] = {}
    for (
        dir_name,
        source_filename,
        patient_fio,
        patient_birthday,
        started_at,
        duration_sec,
    ) in cur.fetchall():
        rows[str(dir_name)] = {
            "patient_fio": patient_fio,
            "birthday": patient_birthday,
            "record_started_at": started_at,
            "duration": duration_sec,
            "source_filename": source_filename,
        }
    return rows

def delete_item_records(connection: Connection, dir_name: str) -> bool:
    """ удаление записи из бд """
    stmt = """ DELETE FROM records WHERE dir_name = ?;"""
    try:
        with connection as conn:
            conn.execute(stmt, (dir_name,))
            return True
    except Exception as err:
        logger.error(f"Ошибка удаления записи из таблицы Records: {err=}")
        return False


def init_db(conn):
    create_table_record(conn)
