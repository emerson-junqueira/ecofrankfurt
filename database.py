"""Módulo de acesso ao banco SQLite da aplicação EcoFrankfurt."""

import sqlite3
from datetime import datetime


def get_connection(db_path: str) -> sqlite3.Connection:
    """Cria conexão com o banco SQLite com acesso por nome de coluna."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str) -> None:
    """Inicializa a tabela principal de coletas, caso ainda não exista."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS coletas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TEXT NOT NULL,
                tipo_material TEXT NOT NULL,
                peso_kg REAL NOT NULL,
                observacao TEXT,
                data_registro TEXT NOT NULL
            )
            """
        )
        conn.commit()


def create_coleta(
    db_path: str,
    data: str,
    tipo_material: str,
    peso_kg: float,
    observacao: str | None = None,
) -> int:
    """Insere uma nova coleta e retorna o ID criado."""
    data_registro = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO coletas (data, tipo_material, peso_kg, observacao, data_registro)
            VALUES (?, ?, ?, ?, ?)
            """,
            (data, tipo_material, peso_kg, observacao, data_registro),
        )
        conn.commit()
        return int(cursor.lastrowid)


def list_coletas(db_path: str) -> list[dict]:
    """Retorna todas as coletas em ordem decrescente de data e ID."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, data, tipo_material, peso_kg, observacao, data_registro
            FROM coletas
            ORDER BY data DESC, id DESC
            """
        ).fetchall()
    return [dict(row) for row in rows]


def delete_coleta(db_path: str, coleta_id: int) -> bool:
    """Exclui uma coleta pelo ID; retorna True se removeu registro."""
    with get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM coletas WHERE id = ?", (coleta_id,))
        conn.commit()
        return cursor.rowcount > 0


def get_total_geral(db_path: str) -> float:
    """Soma total de peso (kg) de todas as coletas."""
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT COALESCE(SUM(peso_kg), 0) AS total FROM coletas").fetchone()
    return float(row["total"])


def get_total_mes_atual(db_path: str) -> float:
    """Soma total de peso (kg) das coletas do mês atual."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            """
            SELECT COALESCE(SUM(peso_kg), 0) AS total
            FROM coletas
            WHERE strftime('%Y-%m', data) = strftime('%Y-%m', 'now', 'localtime')
            """
        ).fetchone()
    return float(row["total"])


def get_totais_por_material(db_path: str) -> list[dict]:
    """Retorna total de peso por tipo de material."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT tipo_material, ROUND(SUM(peso_kg), 2) AS total
            FROM coletas
            GROUP BY tipo_material
            ORDER BY total DESC
            """
        ).fetchall()
    return [dict(row) for row in rows]


def get_evolucao_mensal(db_path: str) -> list[dict]:
    """Retorna evolução mensal de peso coletado."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT strftime('%Y-%m', data) AS mes, ROUND(SUM(peso_kg), 2) AS total
            FROM coletas
            GROUP BY strftime('%Y-%m', data)
            ORDER BY mes ASC
            """
        ).fetchall()
    return [dict(row) for row in rows]


def get_material_mais_coletado(db_path: str) -> str:
    """Retorna o material mais coletado (por peso) ou mensagem padrão."""
    totais = get_totais_por_material(db_path)
    if not totais:
        return "Sem dados"
    return str(totais[0]["tipo_material"]).capitalize()
