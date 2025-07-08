import requests


class RequestsClass:

    def __init__(self, api_link):
        """
        Inicializa com um template de link da API.
        O template deve conter um espaço para substituição de datas, como {data}.
        """
        self.api_link = api_link

    def apiRequest(self, data):
        """
        Método GET para a API, personalizando as datas.
        """
        # Substituir os placeholders na URL pelo intervalo de datas
        api_link = self.api_link.replace("{data}", data)

        try:
            resposta = requests.get(api_link)
            if resposta.status_code == 200:
                self.data = resposta.json()
                print("Status Code:", resposta.status_code)
            else:
                print("Erro na requisição. Status Code:", resposta.status_code)
        except Exception as e:
            print("Erro ao fazer a requisição:", e)
