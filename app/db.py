import os
import sqlite3
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS reportes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    creado TEXT NOT NULL DEFAULT (datetime('now')),
    tipo TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    lat REAL NOT NULL,
    lng REAL NOT NULL,
    nivel TEXT NOT NULL,
    confianza REAL NOT NULL,
    resumen TEXT NOT NULL,
    metodo TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'pendiente',
    validado_por TEXT,
    validado_en TEXT,
    nota TEXT
);
CREATE INDEX IF NOT EXISTS idx_estado ON reportes(estado, creado);
"""


@contextmanager
def conexion():
    con = sqlite3.connect(os.getenv("DB_PATH", "alerta.db"))
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()


def iniciar():
    with conexion() as con:
        con.executescript(SCHEMA)
