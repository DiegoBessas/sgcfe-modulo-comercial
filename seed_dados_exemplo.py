"""
Popula o banco com dados de exemplo (clientes, fornecedores e produtos) para
demonstrar o módulo Comercial. É idempotente: só insere se o banco estiver vazio.

Uso:  python3 seed_dados_exemplo.py
"""
import hashlib
import secrets

from src.Models.database import criar_tabelas, nova_sessao
from src.Models.models import CargoPerfilEnum, Entidade, Item, Perfil, TipoPessoaEnum, Usuario


def obter_usuario_demo(sessao):
    """Retorna o vendedor de demonstração, criando-o se ainda não existir.

    É usado para preencher `vendedor_id` nas vendas. A senha é aleatória e descartada
    (ninguém faz login neste projeto) e é guardada com hash PBKDF2 + salt, nunca em texto puro.
    """
    usuario = sessao.query(Usuario).filter_by(login="vendedor.demo").first()
    if usuario:
        return usuario
    perfil = sessao.query(Perfil).filter_by(cargo=CargoPerfilEnum.VENDAS).first() or Perfil(cargo=CargoPerfilEnum.VENDAS)
    sal = secrets.token_bytes(16)
    derivada = hashlib.pbkdf2_hmac("sha256", secrets.token_bytes(16), sal, 100_000)
    usuario = Usuario(nome="Vendedor Demo", login="vendedor.demo", perfil=perfil,
                      senha_hash=f"pbkdf2_sha256$100000${sal.hex()}${derivada.hex()}")
    sessao.add(usuario)
    sessao.commit()
    return usuario


def popular(sessao) -> bool:
    if sessao.query(Entidade).first() is not None:
        return False

    sessao.add_all([
        Entidade(tipo_pessoa=TipoPessoaEnum.FISICA, razao_social="Maria Souza",
                 nome_fantasia="Maria Souza", cpf_cnpj="111.111.111-11", tipo_entidade="CLIENTE"),
        Entidade(tipo_pessoa=TipoPessoaEnum.JURIDICA, razao_social="Loja Central Ltda",
                 nome_fantasia="Loja Central", cpf_cnpj="11.111.111/0001-11", tipo_entidade="CLIENTE"),
        Entidade(tipo_pessoa=TipoPessoaEnum.JURIDICA, razao_social="Distribuidora Alfa Ltda",
                 nome_fantasia="Alfa Distribuidora", cpf_cnpj="22.222.222/0001-22", tipo_entidade="AMBOS"),
        Entidade(tipo_pessoa=TipoPessoaEnum.JURIDICA, razao_social="Fornecedor Beta S.A.",
                 nome_fantasia="Beta Suprimentos", cpf_cnpj="33.333.333/0001-33", tipo_entidade="FORNECEDOR"),
        Entidade(tipo_pessoa=TipoPessoaEnum.JURIDICA, razao_social="Fornecedor Gama ME",
                 nome_fantasia="Gama Materiais", cpf_cnpj="44.444.444/0001-44", tipo_entidade="FORNECEDOR"),
    ])
    produtos = [
        ("P001", "Caneta esferográfica (cx 50)", 40, 12.00, 25.00),
        ("P002", "Caderno universitário", 25, 9.50, 19.90),
        ("P003", "Mochila escolar", 12, 55.00, 119.90),
        ("P004", "Calculadora científica", 8, 38.00, 79.90),
        ("P005", "Papel A4 (resma)", 60, 18.00, 32.00),
        ("P006", "Estojo", 5, 7.00, 15.00),
    ]
    for cod, nome, estoque, custo, venda in produtos:
        sessao.add(Item(codigo_item=cod, nome=nome, tipo_item="PRODUTO", estoque=estoque,
                        estoque_minimo=5, custo_unitario=custo, preco_venda=venda, ativo=True))
    sessao.commit()
    return True


if __name__ == "__main__":
    criar_tabelas()
    s = nova_sessao()
    print("Dados de exemplo inseridos." if popular(s) else "Banco já possui dados; nada a fazer.")
    obter_usuario_demo(s)
