import pandas as pd

# Criação do range de datas de 2000-01-01 até 2050-12-31 com frequência diária
date_range = pd.date_range(start="2000-01-01", end="2050-12-31", freq="D")

# Criação do DataFrame com as colunas detalhadas
data_df = pd.DataFrame(
    {
        "data_completa": date_range,
        "dia": date_range.day,
        "mes": date_range.month,
        "trimestre": date_range.quarter,
        "ano": date_range.year,
    }
)

data_df.to_csv("datasets/dimData.csv", index=False)
