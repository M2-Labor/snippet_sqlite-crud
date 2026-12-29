"""Demo executável do snippet sqlite-crud em um único comando.

Cria o banco em memória, insere chamados, filtra, atualiza status, busca por
título e imprime o resumo. Não deixa arquivos no repositório.

Uso::

    python run.py
"""

from __future__ import annotations

from db import (
    atualizar_status,
    buscar_por_titulo,
    conectar,
    criar_chamado,
    listar_chamados,
    resumo_por_status,
)


def main() -> int:
    """Executa o fluxo de CRUD e imprime o resultado.

    Returns:
        ``0`` em sucesso.
    """
    conn = conectar()
    try:
        id1 = criar_chamado(conn, "Notebook não liga", "alta")
        id2 = criar_chamado(conn, "Sem acesso ao e-mail", "media")
        id3 = criar_chamado(conn, "Trocar toner da impressora", "baixa")
        print(f"criados: ids={[id1, id2, id3]}")

        atualizar_status(conn, id2, "em_andamento")
        print("abertos:", [c["titulo"] for c in listar_chamados(conn, status="aberto")])
        print("em andamento:", [c["titulo"] for c in listar_chamados(conn, status="em_andamento")])

        achados = buscar_por_titulo(conn, "notebook")
        print("busca 'notebook':", [c["titulo"] for c in achados])
        print("busca injetada:", buscar_por_titulo(conn, "' OR 1=1 --"))

        print("resumo:", resumo_por_status(conn))
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
