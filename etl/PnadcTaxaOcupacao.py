import pandas as pd

from .interfaces.Requests import RequestsClass
from .interfaces.PersistenceManager import PersistenceManager


class PnadcTaxaOcupacao(RequestsClass, PersistenceManager):
    def __init__(self, api_link):
        self.api_link = api_link
        self.data = None
        self.df = None

    def transformarDados(self, chave_json):
        """
        Converte os dados do formato do dataframe `df` em uma tabela com as séries temporais
        para cada localidade e ajusta o período para o formato YYYY-MM-DD.

        Base IBGE
        4093- Pessoas de 14 anos ou mais de idade, total, na força de trabalho, ocupadas, desocupadas, fora da força de trabalho, em situação de informalidade e respectivas taxas e níveis, por sexo

        Variáveis:
        4099- Taxa de desocupação, na semana de referência, das pessoas de 14 anos ou mais de idade
        4096- Taxa de participação na força de trabalho, na semana de referência, das pessoas de 14 anos ou mais de idade
        12466- Taxa de informalidade das pessoas de 14 anos ou mais de idade ocupadas na semana de referência

        Sexo:
        6794 - Total
        4 - Homens
        5 - Mulheres

        Nível Geográfico:
        N1 - Brasil
        N3 - Estados
        """
        if self.data:
            try:
                data = self.data
                self.df = pd.json_normalize(data[0]["resultados"])
                dados_transformados = []

                trimestre_para_mes = {
                    "01": "01",  # Janeiro
                    "02": "04",  # Abril
                    "03": "07",  # Julho
                    "04": "10",  # Outubro
                }

                for i in range(len(self.df["classificacoes"])):
                    categoria = list(
                        self.df["classificacoes"][i][0]["categoria"].values()
                    )[0]
                    series = self.df["series"][i]

                    for serie in series:
                        estado = serie["localidade"]["nome"]
                        for periodo, valor in serie["serie"].items():
                            if valor != "...":
                                ano = periodo[:4]
                                trimestre = periodo[4:]
                                mes = trimestre_para_mes.get(trimestre, "01")
                                dados_transformados.append(
                                    {
                                        "estado": estado,
                                        "categoria": categoria,
                                        "periodo": pd.to_datetime(
                                            f"{ano}-{mes}-01"
                                        ),  # Inclui o dia no formato YYYY-MM-DD
                                        "valor": float(valor),
                                    }
                                )

                self.df = pd.DataFrame(dados_transformados)

            except Exception as e:
                print("Erro ao transformar os dados:", e)
