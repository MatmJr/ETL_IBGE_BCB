import requests
import pandas as pd
import os
from .interfaces.PersistenceManager import PersistenceManager
from .interfaces.Requests import RequestsClass


class EtlBcb(RequestsClass, PersistenceManager):
    def __init__(self, api_link):
        self.api_link = api_link
        self.dados = None
        self.df = None

    
    def transformarDados(self, chave_json):
        """
        Converte os dados do formato do dataframe `df` em uma tabela com as séries temporais
        para cada localidade e ajusta o período para o formato YYYY-MM-DD.

        Base:

        """
        if self.data:
            try:
                data = self.data
                self.df = pd.json_normalize(data[chave_json])

                # Verificar se a coluna 'trimestre' está presente e converter
                if "trimestre" in self.df.columns:
                    print('Coluna "trimestre" encontrada, convertendo para datas...')
                    self.df["trimestre"] = self.df["trimestre"].astype(str)
                    self.df["trimestre"] = self.df["trimestre"].apply(
                        self.trimestre_para_data
                    )
                    self.df["trimestre"] = self.df[
                        "trimestre"
                    ].dt.date  # Converte para o formato de data sem hora
                elif "AnoMes" in self.df.columns:
                    print('Coluna "AnoMes" encontrada, convertendo para datas...')
                    self.df["AnoMes"] = self.df["AnoMes"].astype(str)
                    self.df["AnoMes"] = self.df["AnoMes"].apply(self.anoMes_para_data)
                    self.df["AnoMes"] = self.df[
                        "AnoMes"
                    ].dt.date  # Converte para o formato de data sem hora
                elif "Data" in self.df.columns:
                    print('Coluna "Data" encontrada, convertendo para datas...')
                    self.df["Data"] = self.df["Data"].astype(str)
                    self.df["Data"] = pd.to_datetime(self.df["Data"]).dt.date
                print("Transformação concluída.")
            except KeyError:
                print(f'Chave "{chave_json}" não encontrada nos dados JSON.')
            except Exception as e:
                print("Erro ao transformar os dados:", e)
        else:
            print("Nenhum dado para transformar.")

    @staticmethod
    def trimestre_para_data(trimestre):
        """
        Função para converter o formato de trimestre para data.
        """
        try:
            ano = int(str(trimestre)[:4])
            trimestre_num = int(str(trimestre)[-1])
            mes = (trimestre_num - 1) * 3 + 1
            return pd.to_datetime(f"{ano}-{mes:02d}-01")
        except ValueError:
            print(f"Erro ao converter o trimestre: {trimestre}")
            return pd.NaT  # Retorna data nula se houver erro

    @staticmethod
    def anoMes_para_data(AnoMes):
        """
        Função para converter o formato de AnoMes (ex: 202202) para data.
        """
        try:
            ano = int(str(AnoMes)[:4])  # Ano nos primeiros 4 caracteres
            mes = int(str(AnoMes)[4:6])  # Mês nos últimos 2 caracteres
            return pd.to_datetime(f"{ano}-{mes:02d}-01")  # Formata como 'YYYY-MM-01'
        except ValueError:
            print(f"Erro ao converter o mês/ano: {AnoMes}")
            return pd.NaT  # Retorna data nula se houver erro

    