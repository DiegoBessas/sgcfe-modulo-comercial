"""
Conexão com o banco de dados.

Por padrão usa um arquivo SQLite local (`comercial.db`), de modo que o projeto
roda sem nenhuma instalação adicional. Para usar PostgreSQL (como no sistema
original da turma), defina a variável de ambiente DATABASE_URL, por exemplo:

    DATABASE_URL=postgresql+psycopg2://usuario:senha@servidor:5432/banco

(requer `pip install psycopg2-binary`). Nunca coloque credenciais no código.
"""
import os

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import Session

from src.Models.models import Base

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///comercial.db")

engine = create_engine(DATABASE_URL)


# Colunas acrescentadas depois da primeira versão do módulo. `create_all` não altera
# tabelas que já existem, então elas são adicionadas aqui quando faltam.
_COLUNAS_NOVAS = [
    ("pedido_compras", "fornecedor_id", "INTEGER"),
    ("pedido_compras", "numero_nf", "VARCHAR(50)"),
    ("pedido_compras_itens", "item_id", "INTEGER"),
    ("pedido_compras_itens", "produto", "VARCHAR(100)"),
]


def _garantir_colunas():
    insp = inspect(engine)
    for tabela, coluna, tipo in _COLUNAS_NOVAS:
        if not insp.has_table(tabela):
            continue
        existentes = {c["name"] for c in insp.get_columns(tabela)}
        if coluna not in existentes:
            with engine.begin() as conn:
                conn.execute(text(f"ALTER TABLE {tabela} ADD COLUMN {coluna} {tipo}"))


def criar_tabelas():
    Base.metadata.create_all(engine)
    _garantir_colunas()


def nova_sessao() -> Session:
    return Session(engine)
