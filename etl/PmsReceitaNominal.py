import pandas as pd

from .interfaces.Requests import RequestsClass
from .interfaces.PersistenceManager import PersistenceManager


class PmsReceitaNominal(RequestsClass, PersistenceManager):
    def __init__(self, api_link):
        self.api_link = api_link
        self.data = None
        self.df = None

    def transformarDados(self, chave_json):
        """
        Converte os dados do formato do dataframe `df` em uma tabela com as séries temporais
        para cada localidade e ajusta o período para o formato YYYY-MM-DD.

        Base IBGE
        8688- Índice e variação da receita nominal e do volume de serviços, por atividades de serviços e suas subdivisões (2022 = 100)

        Variáveis:
        11623- PMS - Variação mês/mês imediatamente anterior, com ajuste sazonal (M/M-1)
        11624- PMS - Variação mês/mesmo mês do ano anterior (M/M-12)
        11625- PMS - Variação acumulada no ano (em relação ao mesmo período do ano anterior)
        11626- PMS - Variação acumulada em 12 meses (em relação ao período anterior de 12 meses)

        Tipos de índice (11046):
        56726- Índice de volume de serviços

        Atividades de serviços (12355):
        107071- Total
        106869- 1. Serviços prestados às famílias
        106874- 2. Serviços de informação e comunicação
        31399- 3. Serviços profissionais, administrativos e complementares
        106876- 4. Transportes, serviços auxiliares aos transportes e correio
        31426- 5. Outros serviços
        """
        if self.data:
            try:
                data = self.data
                self.df = pd.json_normalize(data[0][chave_json])

                dados_transformados = []

                for i in range(len(self.df["classificacoes"])):
                    # Extrair o nome da coluna
                    categoria = list(
                        self.df["classificacoes"][i][1]["categoria"].values()
                    )[0]

                    serie = self.df["series"][i][0]["serie"]

                    # Converte os períodos para o formato YYYY-MM
                    for key, value in serie.items():
                        # Ignorar ou tratar valores inválidos
                        if (
                            value == "-" or not value.strip()
                        ):  # Verifica se é um valor inválido
                            continue  # Ignorar registros inválidos
                        try:
                            value_float = float(value)
                        except ValueError:
                            continue  # Ignorar caso o valor ainda não seja conversível
                        periodo = f"{key[:4]}-{key[4:]}-01"
                        dados_transformados.append(
                            {
                                "categoria": categoria,
                                "periodo": pd.to_datetime(periodo),
                                "valor": value_float,
                            }
                        )

                self.df = pd.DataFrame(dados_transformados)

            except Exception as e:
                print("Erro ao transformar os dados:", e)
