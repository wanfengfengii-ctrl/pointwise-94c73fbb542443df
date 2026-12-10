import sqlite3

SCHEMA = 'CREATE TABLE IF NOT EXISTS shots (id TEXT PRIMARY KEY, coupon TEXT NOT NULL, power INTEGER NOT NULL, seconds INTEGER NOT NULL) WITHOUT ROWID'


def connect(path):
    db = sqlite3.connect(path, timeout=30, isolation_level=None)
    db.execute('PRAGMA synchronous=FULL')
    return db


def initialize(path):
    db = connect(path)
    try:
        db.execute('PRAGMA journal_mode=WAL')
        db.execute(SCHEMA)
    finally:
        db.close()


def insert_rows(db, rows):
    db.execute('BEGIN IMMEDIATE')
    try:
        db.executemany('INSERT OR IGNORE INTO shots VALUES(?,?,?,?)', rows)
        db.commit()
    except BaseException:
        db.rollback()
        raise
