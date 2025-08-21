import pandas as pd
from .interfaces.PersistenceManager import PersistenceManager
from .interfaces.Requests import RequestsClass


class IpcaVariacaoMensal(RequestsClass, PersistenceManager):
    def __init__(self, api_link):
        self.api_link = api_link
        self.data = None
        self.df = None

    def transformarDados(self, chave_json):
        """
        Converte os dados do formato do dataframe `df` em uma tabela com as séries temporais
        para cada localidade e ajusta o período para o formato YYYY-MM-DD.

        Base IBGE:
        7060- IPCA - Variação mensal, acumulada no ano, acumulada em 12 meses e peso mensal, para o índice geral, grupos, subgrupos, itens e subitens de produtos e serviços (a partir de janeiro/2020)

        Variáveis:
        63 - IPCA - Variação mensal
        69- IPCA - Variação acumulada no ano
        2265- IPCA - Variação acumulada em 12 meses

        Tipos de índice (11046)
        56736- Índice de volume de vendas no comércio varejista ampliado

        Geral, grupo, subgrupo, item e subitem (315)
        Todos

        Nível geográfico:
        N1 - Brasil
        N7 - Recife
        """
        if self.data:
            try:
                data = self.data
                self.df = pd.json_normalize(data[0][chave_json])

                hierarquia = {1: "Grupo", 2: "Subgrupo", 4: "Item", 7: "Subitem"}

                # Variáveis para armazenar o estado atual da hierarquia
                current_group = None
                current_subgrupo = None
                current_item = None

                results = []

                for i in range(len(self.df["classificacoes"])):
                    classificacoes = self.df["classificacoes"][i][0]["categoria"]
                    series = self.df["series"][i]

                    for codigo, descricao in classificacoes.items():
                        partes = descricao.split(".", 1)
                        prefixo = partes[0]
                        nome = (
                            partes[1].strip() if len(partes) > 1 else descricao.strip()
                        )

                        # Determina o nível hierárquico com base no comprimento do prefixo
                        nivel = hierarquia.get(len(prefixo), "Desconhecido")

                        # Atualiza o estado atual da hierarquia
                        if nivel == "Grupo":
                            current_group = nome
                            current_subgrupo = "Geral"
                            current_item = "Geral"

                            # Capturar séries associadas ao grupo
                            for serie in series:
                                localidade = serie["localidade"]["nome"]
                                for periodo, valor in serie["serie"].items():
                                    ano = periodo[:4]
                                    mes = periodo[4:]
                                    try:
                                        valor_float = float(valor)
                                    except ValueError:
                                        valor_float = None  # Tratar valores inválidos

                                    results.append(
                                        {
                                            "grupo": current_group,
                                            "subgrupo": "Geral",
                                            "item": "Geral",
                                            "subitem": "Geral",
                                            "localidade": localidade,
                                            "periodo": pd.to_datetime(
                                                f"{ano}-{mes}-01"
                                            ),
                                            "valor": valor_float,
                                        }
                                    )

                        elif nivel == "Subgrupo":
                            current_subgrupo = nome
                            current_item = nome

                        elif nivel == "Item":
                            current_item = nome

                        elif nivel == "Subitem":
                            subitem = nome
                            # Processar séries associadas ao subitem
                            for serie in series:
                                localidade = serie["localidade"]["nome"]
                                for periodo, valor in serie["serie"].items():
                                    ano = periodo[:4]
                                    mes = periodo[4:]
                                    try:
                                        valor_float = float(valor)
                                    except ValueError:
                                        valor_float = None

                                    results.append(
                                        {
                                            "grupo": current_group,
                                            "subgrupo": current_subgrupo,
                                            "item": current_item,
                                            "subitem": subitem,
                                            "localidade": localidade,
                                            "periodo": pd.to_datetime(
                                                f"{ano}-{mes}-01"
                                            ),
                                            "valor": valor_float,
                                        }
                                    )

                        else:
                            # Processar Índice Geral diretamente
                            for serie in series:
                                localidade = serie["localidade"]["nome"]
                                for periodo, valor in serie["serie"].items():
                                    ano = periodo[:4]
                                    mes = periodo[4:]
                                    try:
                                        valor_float = float(valor)
                                    except ValueError:
                                        valor_float = None

                                    results.append(
                                        {
                                            "grupo": "Índice Geral",
                                            "subgrupo": "Geral",
                                            "item": "Geral",
                                            "subitem": "Geral",
                                            "localidade": localidade,
                                            "periodo": pd.to_datetime(
                                                f"{ano}-{mes}-01"
                                            ),
                                            "valor": valor_float,
                                        }
                                    )

                # Converte os resultados em DataFrame
                self.df = pd.DataFrame(results)

            except Exception as e:
                print("Erro ao transformar os dados:", e)
