import pandas as pd

from .interfaces.Requests import RequestsClass
from .interfaces.PersistenceManager import PersistenceManager


class PmsReceitaNominalLocalidades(RequestsClass, PersistenceManager):
    def __init__(self, api_link):
        self.api_link = api_link
        self.data = None
        self.df = None

    def transformarDados(self, chave_json):
        """
        Converte os dados do formato do dataframe `df` em uma tabela com as séries temporais
        para cada localidade e ajusta o período para o formato YYYY-MM-DD.

        Base IBGE
        8693- Índice e variação da receita nominal e do volume de serviços, por atividades de serviços (2022 = 100)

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

        Localidades:
        23- Ceará, 26- Pernambuco, 29- Bahia, 31- Minas Gerais, 32- Espírito Santo
        33- Rio de Janeiro, 35- São Paulo, 41- Paraná, 42- Santa Catarina, 43- Rio Grande do Sul
        52- Goiás, 53- Distrito Federal
        """
        if self.data:
            try:
                data = self.data
                self.df = pd.json_normalize(data[0][chave_json])

                dados_transformados = []

                # Iterar sobre classificações e séries
                for i in range(len(self.df["classificacoes"])):
                    categoria = list(
                        self.df["classificacoes"][i][1]["categoria"].values()
                    )[0]
                    series = self.df["series"][i]

                    for serie in series:
                        estado = serie["localidade"]["nome"]
                        for periodo, valor in serie["serie"].items():
                            if (
                                valor == "-" or not valor.strip()
                            ):  # Verifica se é um valor inválido
                                continue  # Ignorar registros inválidos
                            try:
                                valor_float = float(valor)
                            except ValueError:
                                continue
                            dados_transformados.append(
                                {
                                    "localidade": estado,
                                    "categoria": categoria,
                                    "periodo": pd.to_datetime(
                                        f"{periodo[:4]}-{periodo[4:]}-01"
                                    ),
                                    "valor": float(valor_float),
                                }
                            )

                self.df = pd.DataFrame(dados_transformados)

            except Exception as e:
                print("Erro ao transformar os dados:", e)
