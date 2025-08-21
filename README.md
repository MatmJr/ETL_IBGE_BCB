# etBcb - Classe de ETL para API do Banco Central do Brasil

No arquivo `extract.py` temos classe `etlBcb` que é uma ferramenta de ETL (Extração, Transformação e Carga) para extrair dados de uma API do Banco Central do Brasil, transformar esses dados em um DataFrame do Pandas, e carregá-los em um banco de dados SQLite e em um arquivo CSV. A classe inclui métodos para lidar com datas em formatos específicos, como trimestres e ano/mês, facilitando a análise de séries temporais.

No arquivo `main.py` temos uma primeira construção de um dashboard usando as bibliotecas `dash` e `plotly`.

## Funcionalidades

- **Extrair** dados de uma API fornecida.
- **Transformar** dados JSON em um DataFrame do Pandas, com tratamento para colunas de datas no formato de trimestre ou ano/mês.
- **Carregar** dados transformados em um banco de dados SQLite e em um arquivo CSV.

## Dependências

Antes de usar a classe, instale as bibliotecas necessárias:

```bash
pip install -r requeriments.txt
```

## Estrutura dos Métodos

- `requisicao_api()`: Faz a solicitação GET para a API e armazena a resposta JSON.
- `transformar_dados(chave_json)`: Converte os dados JSON em um DataFrame. Detecta e converte automaticamente colunas de trimestre (`20231` para `2023-01-01`) e ano/mês (`202202` para `2022-02-01`).
- `salvar_sqlite(nome_tabela)`: Salva o DataFrame em uma tabela SQLite.
- `salvar_csv(nome_arquivo)`: Salva o DataFrame em um arquivo CSV com formatação brasileira.
- `executar_etl(chave_json, nome_tabela, nome_arquivo)`: Executa o pipeline de ETL completo (extração, transformação e carga).

## Métodos Auxiliares

- `trimestre_para_data(trimestre)`: Converte um código de trimestre (ex: `20231`) para uma data de início do trimestre.
- `anoMes_para_data(AnoMes)`: Converte um código de ano/mês (ex: `202202`) para uma data correspondente ao primeiro dia do mês.

## Exemplo de Uso

Aqui está um exemplo de uso da classe `etBcb`:

```python
from etl_bcb import etBcb

# URL da API do Banco Central do Brasil
url = 'URL_DA_API_AQUI'

# Instanciar a classe com o link da API
etl = etBcb(url)

# Executar o processo ETL completo
etl.executar_etl(chave_json='value', nome_tabela='transacaoCartao', nome_arquivo='transacaoCartao.csv')
```

Esse código extrai dados da API, transforma-os e salva-os em uma tabela SQLite (`transacaoCartao`) e em um arquivo CSV (`transacaoCartao.csv`).

## Tratamento de Datas

A classe foi desenvolvida para identificar e converter colunas de data específicas:

1. **Coluna `trimestre`**: Converte valores como `20231` para o formato `2023-01-01`.
2. **Coluna `AnoMes`**: Converte valores como `202202` para o formato `2022-02-01`.

Essas conversões são aplicadas automaticamente na transformação dos dados, criando uma nova coluna `data` sem o componente de hora.

## Observações

- A estrutura da API deve incluir um JSON com uma chave especificada (`chave_json`) para a transformação dos dados.
- Certifique-se de que a API fornece dados nos formatos esperados para trimestres e ano/mês.
- Ainda podemos extrair novos dados de https://olinda.bcb.gov.br/olinda/servico/MPV_DadosAbertos/versao/v1/aplicacao#!/recursos
