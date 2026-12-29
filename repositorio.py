"""Persistência SQLite dos chamados do MVP."""

from __future__ import annotations

import json
import sqlite3
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS chamados (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    texto TEXT NOT NULL,
    area TEXT NOT NULL,
    prioridade TEXT NOT NULL,
    resumo TEXT NOT NULL,
    revisao_humana INTEGER NOT NULL,
    criado_em TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def conectar(caminho: str = "chamados.db") -> sqlite3.Connection:
    """Abre a conexão e garante o schema."""
    conn = sqlite3.connect(caminho)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def criar_chamado(conn: sqlite3.Connection, texto: str, triagem: dict[str, Any]) -> dict[str, Any]:
    """Insere o chamado triado e devolve o registro criado.

    Args:
        conn: Conexão aberta.
        texto: Texto original do chamado.
        triagem: Saída de ``triagem.classificar``.

    Returns:
        Registro criado (incluindo ``id`` e ``criado_em``).
    """
    cursor = conn.execute(
        "INSERT INTO chamados (texto, area, prioridade, resumo, revisao_humana) "
        "VALUES (?, ?, ?, ?, ?)",
        (
            texto,
            str(triagem["area"]),
            str(triagem["prioridade"]),
            str(triagem["resumo"]),
            1 if triagem.get("revisao_humana") else 0,
        ),
    )
    conn.commit()
    if cursor.lastrowid is None:
        raise RuntimeError("sqlite não retornou o id")
    linhas = listar_chamados(conn)
    return next(c for c in linhas if c["id"] == cursor.lastrowid)


def listar_chamados(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Lista os chamados em ordem de criação."""
    return [
        {
            "id": int(linha["id"]),
            "texto": str(linha["texto"]),
            "area": str(linha["area"]),
            "prioridade": str(linha["prioridade"]),
            "resumo": str(linha["resumo"]),
            "revisao_humana": bool(linha["revisao_humana"]),
            "criado_em": str(linha["criado_em"]),
        }
        for linha in conn.execute("SELECT * FROM chamados ORDER BY id")
    ]


def to_json(registros: list[dict[str, Any]]) -> str:
    """Serializa a lista para JSON em UTF-8."""
    return json.dumps(registros, ensure_ascii=False)
