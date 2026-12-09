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

- **Venda (PDV):** escolha do cliente e da data; inclusão de produtos com preenchimento automático do preço de venda; tabela de itens com remoção; total em tempo real; forma de pagamento (dinheiro, Pix, cartão de crédito ou débito, boleto ou prazo); **validação de estoque** antes de finalizar; registro do vendedor.
- **Compra (entrada de nota fiscal):** escolha do fornecedor, número da NF e data; inclusão de itens com custo unitário; total; finalização da compra (o pedido guarda fornecedor, NF e os produtos comprados).
- **Histórico de vendas:** listagem com indicadores (total de vendas, valor total, vendas do dia), busca por número do pedido, produto ou **nome do cliente**, filtros avançados (período, status e faixa de valor), detalhamento do pedido com seus itens e **exportação do relatório em PDF**.
- **Validações comerciais:** classe `ValidadorComercial` com regras de cliente, vendedor, limite de crédito, preço mínimo, validade de produtos, estoque e dados obrigatórios.

### Integração com estoque e financeiro

O ponto central do módulo é que cada operação dispara efeitos nos outros módulos do ERP **dentro de uma única transação** — se qualquer etapa falha, é feito *rollback* e nada é gravado:

| Operação | Pedido | Estoque | Financeiro |
|---|---|---|---|
| **Venda finalizada** | valida o estoque; grava `pedido_vendas` (com o vendedor) e `pedido_vendas_itens` | **baixa** o estoque e registra movimentação de **saída** | gera lançamento a **receber** — *paga* (dinheiro, Pix, débito) ou *aberta* (demais formas) |
| **Compra registrada** | grava `pedido_compras` (com fornecedor e NF) e `pedido_compras_itens` (com o produto) | **soma** ao estoque, atualiza o **custo unitário** e registra movimentação de **entrada** | gera conta a **pagar** (*aberta*) |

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

Na primeira execução, o programa cria o banco SQLite local (`comercial.db`) e o popula com dados de exemplo (5 pessoas e 6 produtos), além de um vendedor de demonstração, então já é possível registrar vendas e compras e ver o histórico.

**Usando PostgreSQL (opcional).** Defina a variável de ambiente `DATABASE_URL` (veja `.env.example`) e instale o driver: `pip install psycopg2-binary`. Nenhuma credencial é guardada no código.

## Verificação

O módulo foi executado de ponta a ponta em modo gráfico *offscreen*, com banco SQLite temporário, e o resultado conferido:

- **Dados de exemplo:** o *seed* é idempotente (a segunda execução não duplica dados); clientes e fornecedores aparecem nos combos corretos (uma entidade `AMBOS` aparece nos dois).
- **Venda:** duas vendas (R$ 299,50 em Pix e R$ 99,50 em boleto) baixaram o estoque corretamente (mochila 12 → 10; caderno 25 → 17), geraram 3 movimentações de saída e lançamentos financeiros *pago* e *aberto*.
- **Compra:** a compra de 10 unidades elevou o estoque (10 → 20), atualizou o custo para R$ 50,00 e gerou a conta a pagar.
- **Histórico:** vendas listadas e indicadores calculados; buscas por produto (`Mochila` → 1 pedido; `Caderno` → 2) e por número do pedido funcionam; o detalhamento do pedido abre com os dados e os itens corretos.
- **Validações (na tela de venda):** quantidade acima do estoque bloqueia a venda (estoque e pedidos intactos); venda abaixo do mínimo pede confirmação (respondendo "Não" nada é gravado; "Sim" grava); mesmo produto em duas linhas é somado.
- **Vendedor e status:** a venda gravada fica com `vendedor_id` preenchido e status `F`, exibido como "Finalizada" no histórico e encontrado pelo filtro de status.
- **Compra:** o pedido guarda fornecedor, NF, status e os produtos dos itens.
- **Histórico:** o nome do cliente aparece na tabela; a busca por nome (`Loja Central`, `loja cen`) retorna as vendas do cliente e `zzz` retorna nenhuma; vendas antigas com `"FINALIZADO"` continuam aparecendo.
- **Relatório em PDF:** gerado com o diálogo de salvar (testado com o diálogo simulado), contendo cliente, produtos, quantidade, total e status.
- **Banco antigo:** um `comercial.db` criado pela versão anterior foi aberto pela nova e recebeu as colunas novas sem perder a venda existente.

## Diferenças em relação ao repositório original

O código das telas, do histórico e das validações parte do original; o que foi alterado está listado nesta seção e na seguinte ("Correções aplicadas").

| Alteração | Motivo |
|---|---|
| `models.py` sem o trecho final de conexão; criação de `database.py` | O original conectava, no momento do `import`, a um servidor PostgreSQL da turma, com as credenciais escritas no código. Aqui a conexão é configurável por `DATABASE_URL` e o padrão é SQLite local. |
| `main.py` e `seed_dados_exemplo.py` (novos) | Permitir executar o módulo isolado, com dados para demonstração. |
| `historico_vendas_view.py`: adicionado `String` ao `import` do SQLAlchemy | No original, esse import faltava e **qualquer busca digitada no histórico falhava** (`name 'String' is not defined`). |
| Não incluídos: `comercial.py` e o arquivo `comercial` (sem extensão) | Continham classes vazias (`PedidosCompra`, `PedidosVenda`, marcadas "implementar depois") e uma cópia do diálogo de cadastro de produtos, que pertence a outro módulo. |

## Correções aplicadas

A primeira versão deste repositório manteve o código **como no original** e documentava seis limitações encontradas nos testes. Elas foram corrigidas em um commit à parte, para que a diferença fique visível no histórico (`git diff` entre os dois commits):

| # | Limitação encontrada | Correção |
|---|---|---|
| 1 | Venda sem validação de estoque (era possível vender 10 com 2 em estoque e o saldo ficava em -8). | `TelaVenda` agora chama `ValidadorComercial.validar_estoque` antes de gravar. Estoque insuficiente **bloqueia** a venda; venda que deixa o produto abaixo do estoque mínimo **avisa e pede confirmação**. Se o mesmo produto aparece em mais de uma linha, as quantidades são somadas na validação. |
| 2 | `vendedor_id` ficava vazio. | `TelaVenda` aceita `usuario_atual` (ou usa `sistema.usuario_atual`, como no original). O `main.py` passa um vendedor de demonstração, criado pelo *seed* com senha aleatória guardada como hash PBKDF2 com *salt*. |
| 3 | Venda gravada como `"FINALIZADO"`, mas o histórico usa `F`/`P`/`C` (filtro "Finalizada" vazio e texto cru). | A venda passa a ser gravada com `F`. Para não perder dados antigos, o histórico e o filtro também reconhecem `"FINALIZADO"`. |
| 4 | Histórico mostrava o ID do cliente e a busca ignorava clientes. | Coluna e detalhe mostram o nome (nome fantasia ou razão social); a busca procura também pelo nome do cliente. |
| 5 | Compra não guardava fornecedor nem produtos dos itens. | Novas colunas: `pedido_compras.fornecedor_id` e `numero_nf`; `pedido_compras_itens.item_id` e `produto`. Compras passam a gravar `status="F"`. |
| 6 | Botão "Imprimir Relatório" era só um aviso. | Agora é **"Exportar Relatório (PDF)"**: gera um PDF com as vendas exibidas (respeitando busca e filtros) e o valor total. |

**Bancos criados pela versão anterior:** `criar_tabelas()` acrescenta as quatro colunas novas automaticamente (`ALTER TABLE ... ADD COLUMN`) quando elas não existem, então o `comercial.db` antigo continua funcionando; as compras antigas ficam com fornecedor e produtos vazios.

## Limitações restantes

- O módulo roda **isolado**: não há tela de login; o vendedor é fixo (demonstração). Na integração completa, quem fornece o usuário é o sistema principal da turma.
- O relatório em PDF usa fonte e layout simples (tabela HTML renderizada pelo Qt); não há paginação personalizada nem logotipo.
- Não há testes automatizados no repositório; a verificação abaixo foi feita por *scripts* manuais.

## Créditos

Trabalho coletivo da turma de Engenharia de Software da FANS, organizado em grupos de três pessoas; meu grupo ficou responsável por tudo o que envolve o setor Comercial. A integração e a versão final do sistema foram consolidadas no [repositório da turma](https://github.com/SGCFE-ES2FANS/sistema-gestao-erp), onde está o histórico completo de contribuições. O repositório original não define uma licença; este código é de natureza acadêmica.
