# Análise de Transações - ClearBank

Solução completa de análise de transações financeiras desenvolvida em Python, com suporte a validação, limpeza, métricas e relatórios.

## Arquivos Principais

- `transacoes.csv` — CSV de teste com 15 registros (válidos e inválidos).
- `analyze.py` — Script principal: leitura, validação, métricas, suspeitas e exportação JSON.
- `analise_transacoes.ipynb` — Notebook Jupyter que executa a análise.
- `relatorio.json` — Relatório JSON gerado no root do repositório (nome exigido).

## Como Executar (Solução Principal)

### Via terminal:

```bash
python analyze.py transacoes.csv relatorio.json
```

### Via Jupyter Notebook / Colab:

1. Abra o notebook `desafio-final.ipynb` (ou faça upload no Colab).
2. Execute todas as células em ordem (salve com saídas visíveis antes do envio).

```bash
jupyter notebook desafio-final.ipynb
```

Execute a célula que chama `run('transacoes.csv', 'relatorio.json')`.

## Requisitos Obrigatórios Implementados

✓ **Leitura CSV com módulo nativo**: `csv.DictReader`  
✓ **Tratamento de erros**: `try/except` em 3+ situações (FileNotFoundError, conversão de valor e data, processamento por linha)  
✓ **Validação e limpeza**: Rejeita linhas com id vazio/não numérico, cliente_id vazio, data inválida, tipo inválido, valor não numérico ou <= 0  
✓ **Organização em funções**: 9+ funções com responsabilidades bem definidas  
✓ **Manipulação de datas**: Conversão com `strptime`, extração de mês (AAAA-MM), cálculo de intervalo de dias  
✓ **Agrupamento mensal e métricas**: Quantidade, totais de crédito/débito, saldo, média, maior e menor valor  
✓ **Identificação de suspeitas**: Constante `LIMITE_SUSPEITO = 10000.00`, transações acima do limite sinalizadas  
✓ **Exportação JSON**: Estrutura com gerado_em, totais, resumo mensal, transações suspeitas e período analisado  
✓ **Formatação no terminal**: Separadores visuais, moeda formatada (R$), totais válidos/inválidos, período explícito

## Requisitos Opcionais Implementados

### 1. Análise com Pandas

**Arquivo**: `analise_pandas.py`

Implementa a mesma lógica usando pandas para demonstrar domínio de bibliotecas profissionais:

```bash
python analise_pandas.py
```

Compara os resultados entre a solução nativa e pandas (resultado: **idênticos** ✓)

**Funcionalidades**:
- `pd.read_csv()` para carregar dados
- `groupby()` para agrupamento por mês
- Cálculo de métricas idênticas à solução nativa
- Validação de consistência automática

### 2. Visualização com Matplotlib

**Arquivo**: `grafico_mensal.py`

Gera gráfico de barras com saldo mensal:

```bash
python grafico_mensal.py
```

 Gera um arquivo `grafico.png` com (nome exigido):
- Gráfico de barras com saldo por mês
- Título: "Saldo Mensal das Transações"
- Rótulos nos eixos X (Mês) e Y (Saldo em R$)
- Linha de referência em zero
- Grade para melhor leitura
- Valores formatados nos topos/bases das barras

## Instalação de Dependências

### Dependências principais (obrigatórias):
- Python 3.10+
- Módulos nativos: `csv`, `json`, `datetime`, `collections`

### Dependências opcionais:

```bash
pip install -r requirements.txt
```

Ou instale manualmente:

```bash
pip install pandas matplotlib
```

## Exemplo de Saída no Terminal

```
=== Resumo da Limpeza ===

Total de linhas lidas: 15
Linhas válidas: 10
Linhas inválidas: 5

===== RELATÓRIO MENSAL =====

Total de transações válidas: 10
Créditos totais: R$ 122.500,00
Débitos totais: R$ 745,30
Saldo consolidado: R$ 121.754,70
Dias entre transação mais antiga e mais recente: 147

Mês: 2026-01
  Transações: 2
  Total crédito: R$ 3.500,00
  Total débito:  R$ 180,50
  Saldo:         R$ 3.319,50
  Media:         R$ 1.840,25
  Maior valor:   R$ 3.500,00
  Menor valor:   R$ 180,50

===== TRANSAÇÕES SUSPEITAS =====
ID: 5 | Cliente: CLI003 | Data: 2026-02-14 | Valor: R$ 15.000,00
```

## Arquivos do Projeto

```
.
├── analyze.py                      # Solução principal
├── analise_pandas.py              # Versão alternativa com pandas (opcional)
├── grafico_mensal.py              # Gerador de gráfico com matplotlib (opcional)
├── analise_transacoes.ipynb       # Notebook Jupyter
├── transacoes.csv                 # Dados de teste
├── requirements.txt               # Dependências opcionais
├── README.md                      # Este arquivo
├── relatorio.json                 # Relatório gerado (nome exigido)
├── grafico.png                    # Gráfico gerado (nome exigido)
```

## Notas de Implementação

- Todas as linhas inválidas são descartadas silenciosamente sem interromper o processamento.
- Valores monetários usam `Decimal` internamente para precisão e `float` na exportação JSON.
- Datas são validadas rigorosamente no formato AAAA-MM-DD (ISO 8601).
- Constante `LIMITE_SUSPEITO = 10000.00` é facilmente ajustável no script principal.
- Os gráficos salvos em PNG podem ser importados em relatórios ou apresentações.
