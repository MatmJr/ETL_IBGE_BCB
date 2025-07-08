import pandas as pd

from .interfaces.Requests import RequestsClass
from .interfaces.PersistenceManager import PersistenceManager


class PmcReceitaNominal(RequestsClass, PersistenceManager):
    def __init__(self, api_link):
        self.api_link = api_link
        self.data = None
        self.df = None

    def transformarDados(self, chave_json):
        """
        Converte os dados do formato do dataframe `df` em uma tabela com as séries temporais
        para cada localidade e ajusta o período para o formato YYYY-MM-DD.

        Base IBGE:
        8881- Índice e variação da receita nominal e do volume de vendas no comércio varejista ampliado (2022 = 100)

        Variáveis:
        11708- PMC - Variação mês/mês imediatamente anterior, com ajuste sazonal (M/M-1)
        11709- PMC - Variação mês/mesmo mês do ano anterior (M/M-12)
        11710- PMC - Variação acumulada no ano (em relação ao mesmo período do ano anterior)
        11711- PMC - Variação acumulada em 12 meses (em relação ao período anterior de 12 meses)

        Tipos de índice (11046)
        56736- Índice de volume de vendas no comércio varejista ampliado
        """
        if self.data:
            try:
                data = self.data
                self.df = pd.json_normalize(data[0][chave_json][0])

                dados_transformados = []
                for i in range(len(self.df["series"][0])):
                    localidade = self.df["series"][0][i]["localidade"]["nome"]
                    serie = self.df["series"][0][i]["serie"]
                    # Converte os períodos para o formato YYYY-MM
                    for periodo, valor in serie.items():
                        # Ignorar ou tratar valores inválidos
                        if (
                            valor == "-" or not valor.strip()
                        ):  # Verifica se é um valor inválido
                            continue  # Ignorar registros inválidos
                        periodo_formatado = f"{periodo[:4]}-{periodo[4:]}-01"
                        dados_transformados.append(
                            {
                                "localidade": localidade,
                                "periodo": pd.to_datetime(periodo_formatado),
                                "valor": float(valor),
                            }
                        )

                # Cria um DataFrame no formato longo (tidy data)
                self.df = pd.DataFrame(dados_transformados)

            except Exception as e:
                print("Erro ao transformar os dados:", e)
