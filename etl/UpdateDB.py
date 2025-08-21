from etl.bcb import *
from etl.PmcReceitaNominal import *
from etl.PmcReceitaNominalAtividade import *
from etl.PmsReceitaNominal import *
from etl.PmsReceitaNominalLocalidades import *
from etl.PnadcTaxaOcupacao import *
from etl.IpcaVariacaoMensal import *
from etl.IpcaNumeroIndice import *

from dotenv import load_dotenv
import os
import json

_ = load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")


class UpdateDB:
    def __init__(self):
        self.data = None

    def UpdatePmc(self, data):
        """
        Atualiza os dados da base de dados 8881 do IBGE.
        """

        with open("./etl/urls/urls_8881.json", "r") as file:
            urls = json.load(file)

        for key, config in urls.items():
            etl = PmcReceitaNominal(config["url"])
            # Salvar localmente
            etl.etlLocal(
                "resultados",
                data,
                config["nome_tabela"],
                config["unique_columns"],
                config["update_columns"],
                config["csv_file"],
            )
            # Salvar no AWS RDS
            # etl.etlAws(
            #     'resultados',
            #     db_host=DB_HOST,
            #     db_user=DB_USER,
            #     db_password=DB_PASSWORD,
            #     db_name=DB_NAME,
            #     nome_tabela=config["nome_tabela"]
            # )

    def UpdateIpcaNumeroIndice(self, data):
        """
        Atualiza os dados da base de dados 1737 do IBGE.
        """
        with open("./etl/urls/urls_1737.json", "r") as file:
            urls = json.load(file)

        for key, config in urls.items():
            etl = IpcaNumeroIndice(config["url"])

            etl.etlLocal(
                "resultados",
                data,
                config["nome_tabela"],
                config["unique_columns"],
                config["update_columns"],
                config["csv_file"],
            )

    def UpdatePmcAtividades(self, data):
        """
        Atualiza os dados da base de dados 8883 do IBGE.
        """
        with open("./etl/urls/urls_8883.json", "r") as file:
            urls = json.load(file)

        for key, config in urls.items():
            etl = PmcReceitaNominalAtividade(config["url"])

            etl.etlLocal(
                "resultados",
                data,
                config["nome_tabela"],
                config["unique_columns"],
                config["update_columns"],
                config["csv_file"],
            )

    def UpdatePmsAtividades(self, data):
        """
        Atualiza os dados da base de dados 8688 do IBGE.
        """
        with open("./etl/urls/urls_8688.json", "r") as file:
            urls = json.load(file)

        for key, config in urls.items():
            etl = PmsReceitaNominal(config["url"])

            etl.etlLocal(
                "resultados",
                data,
                config["nome_tabela"],
                config["unique_columns"],
                config["update_columns"],
                config["csv_file"],
            )

    def UpdatePmsAtividadesLocalidades(self, data):
        """
        Atualiza os dados da base de dados 8693 do IBGE.
        """
        with open("./etl/urls/urls_8693.json", "r") as file:
            urls = json.load(file)

        for key, config in urls.items():
            etl = PmsReceitaNominalLocalidades(config["url"])

            etl.etlLocal(
                "resultados",
                data,
                config["nome_tabela"],
                config["unique_columns"],
                config["update_columns"],
                config["csv_file"],
            )

    def UpdatePnadcTaxaOcupacao(self, data):
        """
        Atualiza os dados da base de dados 4093 do IBGE.
        """
        with open("./etl/urls/urls_4093.json", "r") as file:
            urls = json.load(file)

        for key, config in urls.items():
            etl = PnadcTaxaOcupacao(config["url"])

            etl.etlLocal(
                "resultados",
                data,
                config["nome_tabela"],
                config["unique_columns"],
                config["update_columns"],
                config["csv_file"],
            )

    def UpdateIpcaVariacaoMensal(self, data):
        """
        Atualiza os dados da base de dados 7060 do IBGE.
        """
        with open("./etl/urls/urls_7060.json", "r") as file:
            urls = json.load(file)

        for key, config in urls.items():
            etl = IpcaVariacaoMensal(config["url"])

            etl.etlLocal(
                "resultados",
                data,
                config["nome_tabela"],
                config["unique_columns"],
                config["update_columns"],
                config["csv_file"],
            )

    def UpdateBancoCentral(self, data):
        """
        Atualiza os dados do Banco Central do Brasil.
        """
        with open("./etl/urls/urls_bancocentral.json", "r") as file:
            urls = json.load(file)

        for key, config in urls.items():
            etl = EtlBcb(config["url"])

            etl.etlLocal(
                "value",
                data,
                config["nome_tabela"],
                config["unique_columns"],
                config["update_columns"],
                config["csv_file"],
            )
