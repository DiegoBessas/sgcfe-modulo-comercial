# SGCFE — Módulo Comercial

Módulo **Comercial** (vendas, compras e histórico de vendas) do **SGCFE**, um sistema de gestão ERP desktop desenvolvido pela turma de Engenharia de Software da FANS (Faculdade de Nova Serrana) como **Trabalho Final de Algoritmos e Estruturas de Dados II**.

Este repositório reúne a parte do sistema pela qual o **meu grupo (três pessoas)** ficou responsável, empacotada para **rodar de forma independente**, sem o banco de dados da turma. O sistema completo, com todos os módulos, está em [SGCFE-ES2FANS/sistema-gestao-erp](https://github.com/SGCFE-ES2FANS/sistema-gestao-erp).

| | |
|---|---|
| **Linguagem / interface** | Python 3 + PyQt6 |
| **Persistência** | SQLAlchemy (ORM) — SQLite local por padrão, PostgreSQL opcional |
| **Contexto** | Trabalho Final de AEDS II, 2º período, FANS (2025) |

## Telas

| Venda | Compra |
|---|---|
| ![Tela de venda](docs/screenshots/tela-venda.png) | ![Tela de compra](docs/screenshots/tela-compra.png) |

![Histórico de vendas](docs/screenshots/historico-vendas.png)

## O que o módulo faz

- **Venda (PDV):** escolha do cliente e da data; inclusão de produtos com preenchimento automático do preço de venda; tabela de itens com remoção; total em tempo real; forma de pagamento (dinheiro, Pix, cartão de crédito ou débito, boleto ou prazo); finalização da venda.
- **Compra (entrada de nota fiscal):** escolha do fornecedor, número da NF e data; inclusão de itens com custo unitário; total; finalização da compra.
- **Histórico de vendas:** listagem com indicadores (total de vendas, valor total, vendas do dia), busca por número do pedido ou por produto, filtros avançados (período, status e faixa de valor) e detalhamento do pedido com seus itens.
- **Validações comerciais:** classe `ValidadorComercial` com regras de cliente, vendedor, limite de crédito, preço mínimo, validade de produtos, estoque e dados obrigatórios.

### Integração com estoque e financeiro

O ponto central do módulo é que cada operação dispara efeitos nos outros módulos do ERP **dentro de uma única transação** — se qualquer etapa falha, é feito *rollback* e nada é gravado:

| Operação | Pedido | Estoque | Financeiro |
|---|---|---|---|
| **Venda finalizada** | grava `pedido_vendas` e `pedido_vendas_itens` | **baixa** o estoque e registra movimentação de **saída** | gera lançamento a **receber** — *paga* (dinheiro, Pix, débito) ou *aberta* (demais formas) |
| **Compra registrada** | grava `pedido_compras` e `pedido_compras_itens` | **soma** ao estoque, atualiza o **custo unitário** e registra movimentação de **entrada** | gera conta a **pagar** (*aberta*) |

## Estrutura

```
sgcfe-modulo-comercial/
├── main.py                      # janela de demonstração com as 3 telas em abas (novo)
├── seed_dados_exemplo.py        # dados de exemplo: clientes, fornecedores, produtos (novo)
├── requirements.txt
├── .env.example                 # exemplo de DATABASE_URL (opcional)
├── docs/                        # diagrama de modelagem e capturas de tela
└── src/
    ├── Models/
    │   ├── models.py            # entidades SQLAlchemy (sem a conexão)  [adaptado]
    │   └── database.py          # conexão via variável de ambiente (novo)
    ├── Components/Comercial/
    │   ├── tela_venda.py        # tela de venda
    │   ├── tela_compra.py       # tela de compra
    │   └── filtros_vendas_dialog.py   # diálogo de filtros do histórico
    ├── Views/
    │   └── historico_vendas_view.py   # histórico de vendas
    └── Utils/
        └── validacoes_comercial.py    # ValidadorComercial
```

## Modelagem de dados

Diagrama produzido pelo grupo na **fase de projeto** (versão inicial):

![Diagrama inicial de modelagem](docs/diagrama-modelagem-inicial.png)

Durante o desenvolvimento, o modelo evoluiu: produto e tabela de preço foram unificados em `itens`; cliente e fornecedor passaram a uma única tabela `entidade` (com `contato`); e foram acrescentadas `movimento_estoque` e `financeiro`, que fazem a integração entre vendas, compras, estoque e contas a pagar/receber. As tabelas usadas pelo módulo são: `itens`, `entidade`, `pedido_vendas`, `pedido_vendas_itens`, `pedido_compras`, `pedido_compras_itens`, `movimento_estoque` e `financeiro`.

## Como executar

```bash
git clone https://github.com/DiegoBessas/sgcfe-modulo-comercial.git
cd sgcfe-modulo-comercial

python3 -m venv .venv
source .venv/bin/activate          # no Windows: .venv\Scripts\activate
pip install -r requirements.txt

python3 main.py
```

Na primeira execução, o programa cria o banco SQLite local (`comercial.db`) e o popula com dados de exemplo (5 pessoas e 6 produtos), então já é possível registrar vendas e compras e ver o histórico.

**Usando PostgreSQL (opcional).** Defina a variável de ambiente `DATABASE_URL` (veja `.env.example`) e instale o driver: `pip install psycopg2-binary`. Nenhuma credencial é guardada no código.

## Verificação

O módulo foi executado de ponta a ponta em modo gráfico *offscreen*, com banco SQLite temporário, e o resultado conferido:

- **Dados de exemplo:** o *seed* é idempotente (a segunda execução não duplica dados); clientes e fornecedores aparecem nos combos corretos (uma entidade `AMBOS` aparece nos dois).
- **Venda:** duas vendas (R$ 299,50 em Pix e R$ 99,50 em boleto) baixaram o estoque corretamente (mochila 12 → 10; caderno 25 → 17), geraram 3 movimentações de saída e lançamentos financeiros *pago* e *aberto*.
- **Compra:** a compra de 10 unidades elevou o estoque (10 → 20), atualizou o custo para R$ 50,00 e gerou a conta a pagar.
- **Histórico:** vendas listadas e indicadores calculados; buscas por produto (`Mochila` → 1 pedido; `Caderno` → 2) e por número do pedido funcionam; o detalhamento do pedido abre com os dados e os itens corretos.
- **Validações:** `validar_estoque` bloqueia a quantidade acima do disponível e avisa quando a venda deixa o estoque abaixo do mínimo.

## Diferenças em relação ao repositório original

O código das telas, do histórico e das validações é uma **cópia fiel** do original, exceto pelos pontos abaixo.

| Alteração | Motivo |
|---|---|
| `models.py` sem o trecho final de conexão; criação de `database.py` | O original conectava, no momento do `import`, a um servidor PostgreSQL da turma, com as credenciais escritas no código. Aqui a conexão é configurável por `DATABASE_URL` e o padrão é SQLite local. |
| `main.py` e `seed_dados_exemplo.py` (novos) | Permitir executar o módulo isolado, com dados para demonstração. |
| `historico_vendas_view.py`: adicionado `String` ao `import` do SQLAlchemy | No original, esse import faltava e **qualquer busca digitada no histórico falhava** (`name 'String' is not defined`). |
| Não incluídos: `comercial.py` e o arquivo `comercial` (sem extensão) | Continham classes vazias (`PedidosCompra`, `PedidosVenda`, marcadas "implementar depois") e uma cópia do diálogo de cadastro de produtos, que pertence a outro módulo. |

## Limitações conhecidas

Identificadas ao testar o módulo; mantidas como no original para preservar o trabalho entregue:

1. **Venda sem validação de estoque:** é possível vender mais do que há (o saldo fica negativo — testado: vender 10 com 2 em estoque resultou em -8). O `ValidadorComercial.validar_estoque` já existe, mas não é chamado pela tela de venda.
2. **Vendedor não registrado:** `pedido_vendas.vendedor_id` fica vazio, pois a tela de venda não recebe o usuário logado.
3. **Status inconsistente:** a venda é gravada com `"FINALIZADO"`, enquanto o histórico e seus filtros usam `F`, `P` e `C`. Por isso o filtro "Finalizada" não retorna nenhuma venda e a coluna de status mostra o texto cru.
4. **Cliente no histórico:** a coluna "Cliente" mostra o ID, não o nome, e a busca não procura por cliente (apesar do texto do campo sugerir).
5. **Itens de compra:** `pedido_compras_itens` não guarda qual produto foi comprado, e `pedido_compras` não guarda o fornecedor (ele aparece apenas no lançamento financeiro).
6. **Funcionalidades pendentes:** o botão "Imprimir Relatório" é apenas um aviso ("será implementada em breve").

## Créditos

Trabalho coletivo da turma de Engenharia de Software da FANS, organizado em grupos de três pessoas; meu grupo ficou responsável por tudo o que envolve o setor Comercial. A integração e a versão final do sistema foram consolidadas no [repositório da turma](https://github.com/SGCFE-ES2FANS/sistema-gestao-erp), onde está o histórico completo de contribuições. O repositório original não define uma licença; este código é de natureza acadêmica.
