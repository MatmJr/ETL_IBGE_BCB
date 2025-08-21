import pandas as pd
from .interfaces.PersistenceManager import PersistenceManager
from .interfaces.Requests import RequestsClass


class IpcaNumeroIndice(PersistenceManager, RequestsClass):
    def __init__(self, api_link):
        self.api_link = api_link
        self.data = None
        self.df = None
    
    def transformarDados(self, chave_json):
        if self.data:
            try:
                data = self.data
                self.df = pd.json_normalize(data[0][chave_json][0])
                dados_transformados = []
                serie = self.df["series"][0][0]["serie"]
                for periodo, valor in serie.items():
                    if ( valor == "..." or valor == "-" or valor == "" or not valor.strip() ):  
                        continue
                    periodo_formatado = f"{periodo[:4]}-{periodo[4:]}"
                    dados_transformados.append(
                        {
                            "periodo": pd.to_datetime(periodo_formatado).date(),
                            "valor": float(valor),
                        }
                    )
                self.df = pd.DataFrame(dados_transformados)
                print(self.df)

            except Exception as e:
                print("Erro ao transformar os dados:", e)