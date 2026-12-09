"""
Janela de demonstração do módulo Comercial do ERP SGCFE.

Reúne as três telas do módulo (Venda, Compra e Histórico de Vendas) em abas.
Este arquivo NÃO faz parte do sistema original da turma: ele existe apenas para
que o módulo possa ser executado de forma independente.

Uso:  python3 main.py
"""
import sys

from PyQt6.QtWidgets import QApplication, QMainWindow, QTabWidget

from src.Models.database import criar_tabelas, nova_sessao
from src.Components.Comercial.tela_venda import TelaVenda
from src.Components.Comercial.tela_compra import TelaCompra
from src.Views.historico_vendas_view import HistoricoVendasWidget
from seed_dados_exemplo import obter_usuario_demo, popular


class JanelaComercial(QMainWindow):
    def __init__(self, sessao, usuario=None):
        super().__init__()
        self.setWindowTitle("SGCFE — Módulo Comercial")
        self.resize(1100, 720)

        self.tela_venda = TelaVenda(sessao=sessao, usuario_atual=usuario)
        self.tela_compra = TelaCompra(sessao=sessao)
        self.historico = HistoricoVendasWidget(sessao)

        self.abas = QTabWidget()
        self.abas.addTab(self.tela_venda, "Venda")
        self.abas.addTab(self.tela_compra, "Compra")
        self.abas.addTab(self.historico, "Histórico de Vendas")
        self.abas.currentChanged.connect(self._atualizar_aba)
        self.setCentralWidget(self.abas)

    def _atualizar_aba(self, indice):
        # Recarrega os dados ao trocar de aba (estoque e vendas mudam entre telas).
        if indice == 0:
            self.tela_venda.carregar_dados_iniciais()
        elif indice == 2:
            self.historico.load_data()


if __name__ == "__main__":
    criar_tabelas()
    sessao = nova_sessao()
    popular(sessao)  # só insere dados de exemplo se o banco estiver vazio
    vendedor = obter_usuario_demo(sessao)  # "usuário logado" usado como vendedor nas vendas

    app = QApplication(sys.argv)
    janela = JanelaComercial(sessao, vendedor)
    janela.show()
    sys.exit(app.exec())
