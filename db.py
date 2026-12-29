"""Persistência de chamados em SQLite com queries parametrizadas.

Demonstra o mínimo de banco de dados relacional sem dependências externas:
schema com constraints, CRUD, filtros e busca sem concatenar SQL (evita
injection via parâmetros do driver).
"""

from __future__ import annotations

import sqlite3

PRIORIDADES = ("baixa", "media", "alta")
STATUS_VALIDOS = ("aberto", "em_andamento", "fechado")

SCHEMA = """
CREATE TABLE IF NOT EXISTS chamados (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL CHECK (length(trim(titulo)) > 0),
    prioridade TEXT NOT NULL CHECK (prioridade IN ('baixa', 'media', 'alta')),
    status TEXT NOT NULL DEFAULT 'aberto' CHECK (status IN ('aberto', 'em_andamento', 'fechado')),
    criado_em TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def conectar(caminho: str = ":memory:") -> sqlite3.Connection:
    """Abre a conexão e garante que o schema exista.

    Args:
        caminho: Caminho do arquivo SQLite ou ``":memory:"`` para in-memory.

    Returns:
        Conexão com ``row_factory`` configurado para acessar colunas por nome.
    """
    conn = sqlite3.connect(caminho)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def criar_chamado(conn: sqlite3.Connection, titulo: str, prioridade: str = "media") -> int:
    """Insere um chamado e retorna o id gerado.

    Args:
        conn: Conexão aberta.
        titulo: Texto do chamado (não vazio).
        prioridade: Uma de ``baixa``, ``media`` ou ``alta``.

    Returns:
        Id do chamado inserido.

    Raises:
        ValueError: Se o título for vazio ou a prioridade for inválida.
    """
    titulo_limpo = titulo.strip()
    if not titulo_limpo:
        raise ValueError("titulo não pode ser vazio")
    if prioridade not in PRIORIDADES:
        raise ValueError(f"prioridade inválida: {prioridade!r}")

    cursor = conn.execute(
        "INSERT INTO chamados (titulo, prioridade) VALUES (?, ?)",
        (titulo_limpo, prioridade),
    )
    conn.commit()
    if cursor.lastrowid is None:
        raise RuntimeError("sqlite não retornou o id do chamado")
    return cursor.lastrowid


def listar_chamados(conn: sqlite3.Connection, status: str | None = None) -> list[sqlite3.Row]:
    """Lista chamados, opcionalmente filtrando por status.

    Args:
        conn: Conexão aberta.
        status: Status exato ou ``None`` para todos.

    Returns:
        Chamados ordenados por id.

    Raises:
        ValueError: Se o status informado não existir.
    """
    if status is None:
        return list(conn.execute("SELECT * FROM chamados ORDER BY id"))
    if status not in STATUS_VALIDOS:
        raise ValueError(f"status inválido: {status!r}")
    return list(
        conn.execute("SELECT * FROM chamados WHERE status = ? ORDER BY id", (status,))
    )


def atualizar_status(conn: sqlite3.Connection, chamado_id: int, novo_status: str) -> bool:
    """Atualiza o status de um chamado.

    Args:
        conn: Conexão aberta.
        chamado_id: Id do chamado.
        novo_status: Um de ``aberto``, ``em_andamento`` ou ``fechado``.

    Returns:
        ``True`` se o chamado existia e foi atualizado; ``False`` caso contrário.

    Raises:
        ValueError: Se o status for inválido.
    """
    if novo_status not in STATUS_VALIDOS:
        raise ValueError(f"status inválido: {novo_status!r}")
    cursor = conn.execute(
        "UPDATE chamados SET status = ? WHERE id = ?",
        (novo_status, chamado_id),
    )
    conn.commit()
    return cursor.rowcount > 0


def buscar_por_titulo(conn: sqlite3.Connection, termo: str) -> list[sqlite3.Row]:
    """Busca chamados cujo título contém ``termo``.

    O termo é passado como parâmetro (``?``), nunca concatenado no SQL.

    Args:
        conn: Conexão aberta.
        termo: Texto procurado.

    Returns:
        Chamados encontrados, ordenados por id.
    """
    padrao = f"%{termo}%"
    return list(
        conn.execute(
            "SELECT * FROM chamados WHERE titulo LIKE ? ORDER BY id",
            (padrao,),
        )
    )


def resumo_por_status(conn: sqlite3.Connection) -> dict[str, int]:
    """Conta chamados por status.

    Args:
        conn: Conexão aberta.

    Returns:
        Dicionário status -> quantidade (apenas status presentes).
    """
    linhas = conn.execute(
        "SELECT status, COUNT(*) AS total FROM chamados GROUP BY status"
    )
    return {linha["status"]: linha["total"] for linha in linhas}
