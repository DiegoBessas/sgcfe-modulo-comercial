"""
Conexão com o banco de dados.

Por padrão usa um arquivo SQLite local (`comercial.db`), de modo que o projeto
roda sem nenhuma instalação adicional. Para usar PostgreSQL (como no sistema
original da turma), defina a variável de ambiente DATABASE_URL, por exemplo:

    DATABASE_URL=postgresql+psycopg2://usuario:senha@servidor:5432/banco

(requer `pip install psycopg2-binary`). Nunca coloque credenciais no código.
"""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from src.Models.models import Base

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///comercial.db")

engine = create_engine(DATABASE_URL)


def criar_tabelas():
    Base.metadata.create_all(engine)


def nova_sessao() -> Session:
    return Session(engine)
