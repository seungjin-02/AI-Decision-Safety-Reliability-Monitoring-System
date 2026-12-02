import sqlite3
import pytest

@pytest.fixture
def db_connection(tmp_path):
    db_path = tmp_path / "practice.db"
    connection = sqlite3.connect(db_path)

    connection.execute("""
        CREATE TABLE alerts (
            alert_id INTEGER PRIMARY KEY,
            event_id TEXT NOT NULL
        )
    """)

    print("1. DB 준비:", db_path)

    try:
        yield connection
    finally:
        print("3. DB 연결 정리")
        connection.close()

def test_insert_alert(db_connection):
    print("2. 테스트 실행")

    db_connection.execute(
        "INSERT INTO alerts (event_id) VALUES (?)",
        ("evt-m30-001",),
    )
    db_connection.commit()

    row = db_connection.execute(
        "SELECT event_id FROM alerts"
    ).fetchone()

    assert row == ("evt-m30-001",)
