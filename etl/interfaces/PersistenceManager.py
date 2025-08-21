from sqlalchemy import (
    create_engine,
    inspect,
    MetaData,
    Table,
    Column,
    Integer,
    Float,
    String,
    Date,
    DateTime,
)
from sqlalchemy.dialects.mysql import insert as mysql_insert
import pandas as pd
import numpy as np
import os
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from dotenv import load_dotenv

# Diretório onde o arquivo será salvo
# directory = "datasets"

# # Verifica se o diretório já existe, caso contrário, cria o diretório
# if not os.path.exists(directory):
#     os.makedirs(directory)

_ = load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")


class PersistenceManager:

    def salvarSqlite(self, nome_tabela, unique_columns, update_columns):
        """
        Salva um DataFrame em um banco SQLite usando upsert de forma genérica.

        Parâmetros:
        - nome_tabela: nome da tabela no banco.
        - unique_columns: lista com os nomes das colunas que formam a chave única.
        - update_columns: lista com os nomes das colunas que devem ser atualizadas em caso de conflito.

        Exemplo de uso:
        df = pd.DataFrame(dados)
        etl = ETLProcess(df)
        etl.salvarSqlite("minha_tabela", unique_columns=["localidade", "periodo"], update_columns=["valor"])
        """
        nome_banco = "datasets/fecomdb.db"
        # Garante que o diretório do banco exista
        diretorio = os.path.dirname(nome_banco)
        if not os.path.exists(diretorio):
            os.makedirs(diretorio)

        if self.df is not None:
            try:
                engine = create_engine(f"sqlite:///{nome_banco}")
                insp = inspect(engine)
                metadata = MetaData()

                if nome_tabela not in insp.get_table_names():
                    print(
                        f'Tabela "{nome_tabela}" não existe. Será criada automaticamente.'
                    )
                    colunas = []
                    for col_name, dtype in self.df.dtypes.items():
                        tipo_str = str(dtype)
                        # Se a coluna está na lista unique_columns, defina-a como primary_key
                        if col_name in unique_columns:
                            pk = True
                        else:
                            pk = False
                        if "int" in tipo_str:
                            col_type = Integer
                        elif "float" in tipo_str:
                            col_type = Float
                        elif "datetime" in tipo_str:
                            col_type = DateTime
                        else:
                            col_type = String
                        colunas.append(Column(col_name, col_type, primary_key=pk))

                    tabela = Table(nome_tabela, metadata, *colunas)
                    metadata.create_all(engine)
                else:
                    tabela = Table(nome_tabela, metadata, autoload_with=engine)

                registros = self.df.to_dict(orient="records")

                with engine.begin() as connection:
                    for registro in registros:
                        stmt = sqlite_insert(tabela).values(**registro)
                        stmt = stmt.on_conflict_do_update(
                            index_elements=unique_columns,
                            set_={col: stmt.excluded[col] for col in update_columns},
                        )
                        connection.execute(stmt)

                print(
                    f'Dados salvos na tabela "{nome_tabela}" do banco "{nome_banco}".'
                )
            except Exception as e:
                print("Erro ao salvar os dados no banco de dados SQLite:", e)
        else:
            print("Nenhum dado para salvar no banco de dados.")

    def salvarCsv(self, nome_arquivo):
        """
        Método para salvar o CSV.
        """
        if self.df is not None:
            try:
                self.df.to_csv(
                    f"datasets/{nome_arquivo}",
                    sep=";",
                    decimal=",",
                    encoding="utf-8-sig",
                )
                print(f'Dados salvos no arquivo CSV "{nome_arquivo}".')
            except Exception as e:
                print("Erro ao salvar o CSV:", e)
        else:
            print("Nenhum dado no CSV.")

    def salvarMysql(self, nome_tabela, unique_columns, update_columns):
        """
        Salva um DataFrame em um banco MySQL usando upsert de forma genérica.

        Parâmetros:
        - nome_tabela: nome da tabela no banco.
        - unique_columns: lista com os nomes das colunas que formam a chave única.
        - update_columns: lista com os nomes das colunas que devem ser atualizadas em caso de conflito.

        Exemplo de uso:
        df = pd.DataFrame(dados)
        etl = ETLProcess(df)
        etl.salvarMysql("minha_tabela", unique_columns=["localidade", "periodo"], update_columns=["valor"])
        """

        if self.df is not None:
            try:
                # Conectar ao banco MySQL no RDS
                engine = create_engine(
                    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
                )
                insp = inspect(engine)
                metadata = MetaData()

                # Se a tabela não existir, cria-a definindo as colunas de unicidade como chave primária
                if nome_tabela not in insp.get_table_names():
                    print(
                        f'Tabela "{nome_tabela}" não existe. Será criada automaticamente.'
                    )
                    colunas = []
                    for col_name, dtype in self.df.dtypes.items():
                        tipo_str = str(dtype)
                        # Se a coluna está na lista de unique_columns, marque-a como chave primária
                        pk = True if col_name in unique_columns else False
                        if "int" in tipo_str:
                            col_type = Integer
                        elif "float" in tipo_str:
                            col_type = Float
                        elif "datetime" in tipo_str:
                            col_type = Date
                        else:
                            col_type = String(100)
                        colunas.append(Column(col_name, col_type, primary_key=pk))

                    tabela = Table(nome_tabela, metadata, *colunas)
                    metadata.create_all(engine)
                else:
                    tabela = Table(nome_tabela, metadata, autoload_with=engine)

                # Converter o DataFrame para uma lista de dicionários
                registros = self.df.replace({np.nan: None}).to_dict(orient="records")

                # Para cada registro, usar INSERT com ON DUPLICATE KEY UPDATE
                with engine.begin() as connection:
                    for registro in registros:
                        stmt = mysql_insert(tabela).values(**registro)
                        stmt = stmt.on_duplicate_key_update(
                            {col: stmt.inserted[col] for col in update_columns}
                        )
                        connection.execute(stmt)

                print(
                    f'Dados salvos na tabela "{nome_tabela}" do banco MySQL "{DB_NAME}".'
                )
            except Exception as e:
                print("Erro ao salvar os dados no banco de dados MySQL:", e)
        else:
            print("Nenhum dado para salvar no banco de dados MySQL.")

    def etlLocal(
        self,
        chave_json,
        data,
        nome_tabela,
        unique_columns,
        update_columns,
        nome_arquivo,
    ):
        """
        Método para executar todo o processo de ETL e salvar os dados localmente.
        """
        # Executar extração
        self.apiRequest(data)

        # Transformar os dados
        self.transformarDados(chave_json)

        # Salvar no banco
        self.salvarMysql(nome_tabela, unique_columns, update_columns)

        #self.salvarSqlite(nome_tabela, unique_columns, update_columns)

        # Salvar em CSV
        # self.salvarCsv(nome_arquivo)
