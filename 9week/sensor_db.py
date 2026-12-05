import sqlite3                      # Python 기본 SQLite 모듈

DB_PATH = "sensors.db"

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS readings (
  id INTEGER PRIMARY KEY AUTOINCREMENT,  -- 고유 번호
  timestamp TEXT NOT NULL,               -- 측정 시각: 필수
  temperature REAL,                      -- 온도: NULL 허용
  humidity REAL,                         -- 습도: NULL 허용
  status TEXT NOT NULL,                  -- 정상·오류 상태
  device_id TEXT NOT NULL,               -- 장치 식별자
  error_message TEXT                     -- 오류 원인
)
"""

INSERT_SQL = """
INSERT INTO readings (
  timestamp, temperature, humidity,
  status, device_id, error_message
) VALUES (?, ?, ?, ?, ?, ?)
"""


def connect():
    return sqlite3.connect(DB_PATH)  # DB 연결·생성


def create_table(conn):
    conn.execute(CREATE_SQL)         # 테이블이 있으면 다시 만들지 않음
    conn.commit()


def insert_record(conn, record):
    try:
        with conn:                   # 성공 시 commit, 예외 시 rollback
            conn.execute(INSERT_SQL, (
                record["timestamp"], record["temperature"],
                record["humidity"], record["status"],
                record["device_id"], record["error_message"],
            ))
    except sqlite3.Error as exc:
        print("DB 저장 실패:", exc)
        raise