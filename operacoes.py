"""
operacoes.py
------------
This is where the business rules live: the functions that actually do
the work of registering, searching, updating and generating statistics
for the containers in the yard.

Each function opens its own connection and closes it at the end. This is
good practice for small programs: it avoids leaving "dangling" open
connections.
"""

import sqlite3
from datetime import datetime
import database

# Possible statuses of a container in the yard.
# Using a fixed list prevents typos (e.g. "Stord" instead of "Stored").
STATUS_VALIDOS = ["Waiting", "Stored", "In Transit", "Loaded/Departed"]


def hoje():
    """Returns the current date/time formatted as text."""
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def cadastrar_container(numero, tipo, cliente_navio, bloco, fileira, andar, observacoes=""):
    """
    Adds a new container to the yard.
    Returns (True, message) on success, or (False, message) on error.
    """
    conexao = database.conectar()
    cursor = conexao.cursor()

    try:
        cursor.execute("""
            INSERT INTO containers
                (numero_container, tipo, cliente_navio, bloco, fileira, andar, status, data_entrada, observacoes)
            VALUES (?, ?, ?, ?, ?, ?, 'Waiting', ?, ?)
        """, (numero.upper(), tipo, cliente_navio, bloco.upper(), fileira.upper(), andar, hoje(), observacoes))

        conexao.commit()
        return True, f"Container {numero.upper()} registered successfully."

    except sqlite3.IntegrityError:
        # This happens if the container number already exists (UNIQUE field)
        return False, f"A container with number {numero.upper()} is already registered."

    finally:
        # 'finally' guarantees the connection always closes, even on error
        conexao.close()


def listar_containers(status=None, bloco=None):
    """
    Lists containers, with optional filters by status and/or block.
    If no filter is given, lists all of them.
    """
    conexao = database.conectar()
    cursor = conexao.cursor()

    query = "SELECT * FROM containers WHERE 1=1"
    parametros = []

    if status:
        query += " AND status = ?"
        parametros.append(status)

    if bloco:
        query += " AND bloco = ?"
        parametros.append(bloco.upper())

    query += " ORDER BY data_entrada DESC"

    cursor.execute(query, parametros)
    resultados = cursor.fetchall()
    conexao.close()
    return resultados


def buscar_container(numero):
    """Looks up a single container by number. Returns None if not found."""
    conexao = database.conectar()
    cursor = conexao.cursor()
    cursor.execute("SELECT * FROM containers WHERE numero_container = ?", (numero.upper(),))
    resultado = cursor.fetchone()
    conexao.close()
    return resultado


def atualizar_status(numero, novo_status):
    """Updates a container's status (e.g. from 'Waiting' to 'Stored')."""
    if novo_status not in STATUS_VALIDOS:
        return False, f"Invalid status. Use one of: {', '.join(STATUS_VALIDOS)}"

    conexao = database.conectar()
    cursor = conexao.cursor()

    # If the new status is "departed", also record the exit date
    if novo_status == "Loaded/Departed":
        cursor.execute("""
            UPDATE containers SET status = ?, data_saida = ?
            WHERE numero_container = ?
        """, (novo_status, hoje(), numero.upper()))
    else:
        cursor.execute("""
            UPDATE containers SET status = ?
            WHERE numero_container = ?
        """, (novo_status, numero.upper()))

    linhas_afetadas = cursor.rowcount
    conexao.commit()
    conexao.close()

    if linhas_afetadas == 0:
        return False, f"Container {numero.upper()} not found."
    return True, f"Container {numero.upper()} status updated to '{novo_status}'."


def atualizar_posicao(numero, bloco, fileira, andar):
    """Moves a container to a new position in the yard."""
    conexao = database.conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        UPDATE containers SET bloco = ?, fileira = ?, andar = ?
        WHERE numero_container = ?
    """, (bloco.upper(), fileira.upper(), andar, numero.upper()))

    linhas_afetadas = cursor.rowcount
    conexao.commit()
    conexao.close()

    if linhas_afetadas == 0:
        return False, f"Container {numero.upper()} not found."
    return True, f"Container {numero.upper()} moved to Block {bloco.upper()}, Row {fileira.upper()}, Tier {andar}."


def estatisticas():
    """
    Builds a summary of the yard: total containers by status and by block.
    Returns a dictionary with this information.
    """
    conexao = database.conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT COUNT(*) as total FROM containers")
    total = cursor.fetchone()["total"]

    cursor.execute("""
        SELECT status, COUNT(*) as quantidade
        FROM containers
        GROUP BY status
    """)
    por_status = cursor.fetchall()

    cursor.execute("""
        SELECT bloco, COUNT(*) as quantidade
        FROM containers
        WHERE status != 'Loaded/Departed'
        GROUP BY bloco
        ORDER BY quantidade DESC
    """)
    por_bloco = cursor.fetchall()

    conexao.close()
    return {
        "total": total,
        "por_status": por_status,
        "por_bloco": por_bloco,
    }
