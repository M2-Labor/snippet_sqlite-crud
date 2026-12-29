"""Testes do módulo db (SQLite in-memory)."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator

import pytest

from db import (
    atualizar_status,
    buscar_por_titulo,
    conectar,
    criar_chamado,
    listar_chamados,
    resumo_por_status,
)


@pytest.fixture
def conn() -> Iterator[sqlite3.Connection]:
    """Conexão in-memory com patches aplicados."""
    conexao = conectar()
    yield conexao
    conexao.close()


def test_criar_e_listar_chamado(conn: sqlite3.Connection) -> None:
    """Cria um chamado e ele aparece na listagem."""
    id_ = criar_chamado(conn, "Notebook não liga", "alta")
    chamados = listar_chamados(conn)
    assert len(chamados) == 1
    assert chamados[0]["id"] == id_
    assert chamados[0]["titulo"] == "Notebook não liga"
    assert chamados[0]["prioridade"] == "alta"
    assert chamados[0]["status"] == "aberto"


def test_titulo_vazio_e_rejeitado(conn: sqlite3.Connection) -> None:
    """Título em branco levanta ValueError."""
    with pytest.raises(ValueError, match="titulo"):
        criar_chamado(conn, "   ", "baixa")


def test_prioridade_invalida_e_rejeitada(conn: sqlite3.Connection) -> None:
    """Prioridade fora do conjunto levanta ValueError."""
    with pytest.raises(ValueError, match="prioridade"):
        criar_chamado(conn, "Teste", "urgente")


def test_filtrar_por_status(conn: sqlite3.Connection) -> None:
    """Filtro por status retorna apenas os chamados daquele status."""
    id1 = criar_chamado(conn, "Chamado 1", "alta")
    criar_chamado(conn, "Chamado 2", "baixa")
    atualizar_status(conn, id1, "fechado")

    abertos = [c["titulo"] for c in listar_chamados(conn, status="aberto")]
    fechados = [c["titulo"] for c in listar_chamados(conn, status="fechado")]
    assert abertos == ["Chamado 2"]
    assert fechados == ["Chamado 1"]


def test_status_invalido_no_filtro_levanta_erro(conn: sqlite3.Connection) -> None:
    """Status desconhecido no filtro levanta ValueError."""
    with pytest.raises(ValueError, match="status"):
        listar_chamados(conn, status="cancelado")


def test_atualizar_status_existente(conn: sqlite3.Connection) -> None:
    """Atualização de status retorna True e altera o registro."""
    id_ = criar_chamado(conn, "Atualizar", "media")
    assert atualizar_status(conn, id_, "em_andamento") is True
    assert listar_chamados(conn)[0]["status"] == "em_andamento"


def test_atualizar_status_inexistente_retorna_false(conn: sqlite3.Connection) -> None:
    """Atualizar id inexistente retorna False."""
    assert atualizar_status(conn, 999, "fechado") is False


def test_busca_por_titulo_encontra_parcial(conn: sqlite3.Connection) -> None:
    """Busca por título encontra correspondência parcial sem diferenciar caixa."""
    criar_chamado(conn, "Notebook sem som", "media")
    criar_chamado(conn, "Impressora travada", "baixa")
    titulos = [c["titulo"] for c in buscar_por_titulo(conn, "NOTEBOOK")]
    assert titulos == ["Notebook sem som"]


def test_busca_nao_sofre_injection(conn: sqlite3.Connection) -> None:
    """Payload de SQL injection é tratado como texto literal."""
    criar_chamado(conn, "Chamado real", "media")
    achados = buscar_por_titulo(conn, "' OR 1=1 --")
    assert achados == []


def test_resumo_por_status(conn: sqlite3.Connection) -> None:
    """Resumo conta chamados agrupados por status."""
    criar_chamado(conn, "A", "media")
    criar_chamado(conn, "B", "media")
    id_c = criar_chamado(conn, "C", "alta")
    atualizar_status(conn, id_c, "fechado")

    assert resumo_por_status(conn) == {"aberto": 2, "fechado": 1}
