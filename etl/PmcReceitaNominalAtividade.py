import pandas as pd

from .interfaces.Requests import RequestsClass
from .interfaces.PersistenceManager import PersistenceManager


class PmcReceitaNominalAtividade(RequestsClass, PersistenceManager):
    def __init__(self, api_link):
        self.api_link = api_link
        self.data = None
        self.df = None

    def transformarDados(self, chave_json):
        """
        Converte os dados do formato do dataframe `df` em uma tabela com as séries temporais
        para cada localidade e ajusta o período para o formato YYYY-MM-DD.

        Base IBGE:
        8883- Índice e variação da receita nominal e do volume de vendas no comércio varejista ampliado, por atividades (2022 = 100)

        Variáveis:
        11708- PMC - Variação mês/mês imediatamente anterior, com ajuste sazonal (M/M-1)
        11709- PMC - Variação mês/mesmo mês do ano anterior (M/M-12)
        11710- PMC - Variação acumulada no ano (em relação ao mesmo período do ano anterior)
        11711- PMC - Variação acumulada em 12 meses (em relação ao período anterior de 12 meses)

        Tipos de índice (11046)
        56736- Índice de volume de vendas no comércio varejista ampliado

        Atividades(85):
        Todas


        Nível geográfico
        N1- Brasil
        N3- Unidade da Federação (estados) - Todas
        """

        if self.data:
            try:
                dados_json = self.data
                self.df = pd.json_normalize(dados_json[0][chave_json])

                dados_transformados = []

                for i in range(len(self.df["classificacoes"])):
                    # Nome da atividade
                    atividade = list(
                        self.df["classificacoes"][i][1]["categoria"].values()
                    )[0]

                    # Iterar sobre as séries
                    for j in range(len(self.df["series"][i])):
                        localidade = self.df["series"][i][j]["localidade"][
                            "nome"
                        ]  # Nome da localidade
                        serie = self.df["series"][i][j]["serie"]  # Série de valores

                        # Transformar o período e valor em formato tabular
                        for periodo, valor in serie.items():
                            # Ignorar ou tratar valores inválidos
                            if (
                                valor == "-" or not valor.strip()
                            ):  # Verifica se é um valor inválido
                                continue  # Ignorar registros inválidos

                            try:
                                valor_float = float(valor)
                            except ValueError:
                                continue  # Ignorar caso o valor ainda não seja conversível

                            periodo_formatado = (
                                f"{periodo[:4]}-{periodo[4:]}-01"  # Formato YYYY-MM
                            )
                            dados_transformados.append(
                                {
                                    "atividade": atividade,
                                    "localidade": localidade,
                                    "periodo": pd.to_datetime(periodo_formatado),
                                    "valor": valor_float,
                                }
                            )

                # Criar o DataFrame tabular
                self.df = pd.DataFrame(dados_transformados)

            except Exception as e:
                print(f"Erro ao requisitar ou processar dados da API: {e}")
