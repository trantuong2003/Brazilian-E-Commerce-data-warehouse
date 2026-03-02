from airflow.hooks.postgres_hook import PostgresHook
import pandas as pd
from sqlalchemy import create_engine

class PostgresOperators:
    def __init__(self, conn_id):
        self.conn_id = conn_id
        self.hook = PostgresHook(postgres_conn_id=self.conn_id)

    def get_connection(self):
        return self.hook.get_conn()

    def get_data_to_pd(self, sql):
        return self.hook.get_pandas_df(sql)
    

    def save_data_to_postgres(self, df, table_name, schema='public', if_exists='replace'):# Lưu dữ liệu từ pandas.DataFrame vào bảng PostgreSQL
        conn = self.hook.get_uri() # lấy chuỗi kết nối từ hook
        engine = create_engine(conn) # tạo engine SQLAlchemy từ chuỗi kết nối
        df.to_sql(table_name, engine, schema=schema, if_exists=if_exists, index=False) # lưu dữ liệu vào bảng PostgreSQL

    def execute_query(self, sql):
        self.hook.run(sql)   