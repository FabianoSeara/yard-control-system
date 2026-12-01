"""
database.py
------------
Handles everything related to the database:
- Opening the connection to SQLite
- Creating the table (if it doesn't exist yet)

Why keep this in its own file?
Because if you ever want to swap SQLite for another database
(e.g. PostgreSQL), you only need to change this file — the rest of the
program stays the same.
"""

import sqlite3
import os

# Path to the database file (lives in the same folder as the project)
DB_PATH = os.path.join(os.path.dirname(__file__), "patio.db")


def conectar():
    """
    Opens and returns a connection to the SQLite database.
    row_factory = sqlite3.Row lets you access columns by name,
    e.g. linha["numero_container"], instead of only by index linha[0].
    """
    conexao = sqlite3.connect(DB_PATH)
    conexao.row_factory = sqlite3.Row
    return conexao


def criar_tabela():
    """
    Creates the 'containers' table if it doesn't exist yet.
    This is safe to run every time the program starts —
    "IF NOT EXISTS" prevents existing data from being wiped.
    """
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS containers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_container TEXT NOT NULL UNIQUE,
            tipo TEXT NOT NULL,
            cliente_navio TEXT,
            bloco TEXT,
            fileira TEXT,
            andar TEXT,
            status TEXT NOT NULL DEFAULT 'Waiting',
            data_entrada TEXT NOT NULL,
            data_saida TEXT,
            observacoes TEXT
        )
    """)

    conexao.commit()
    conexao.close()
