import sqlite3
from pathlib import Path
from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin', 'user'))
);
CREATE TABLE IF NOT EXISTS ternak (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode TEXT NOT NULL UNIQUE,
    jenis TEXT NOT NULL,
    umur TEXT,
    jenis_kelamin TEXT,
    berat REAL NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'Sehat'
);
CREATE TABLE IF NOT EXISTS pakan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    stok_kg REAL NOT NULL DEFAULT 0,
    keterangan TEXT
);
CREATE TABLE IF NOT EXISTS kesehatan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ternak_id INTEGER NOT NULL,
    tanggal TEXT NOT NULL,
    keluhan TEXT NOT NULL,
    tindakan TEXT,
    status TEXT NOT NULL DEFAULT 'Sehat',
    FOREIGN KEY (ternak_id) REFERENCES ternak(id) ON DELETE CASCADE
);
"""

def get_db():
    if "db" not in g:
        db_path = current_app.config["DATABASE"]
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    db = get_db()
    db.executescript(SCHEMA)
    db.commit()

def init_app(app):
    app.teardown_appcontext(close_db)
