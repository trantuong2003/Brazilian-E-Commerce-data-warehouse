# file này là một DAG Airflow dùng để: Extract (trích xuất) dữ liệu từ MySQL và Load (nạp) dữ liệu đó vào PostgreSQL – tầng staging

from airflow import DAG # khai báo DAG
from airflow.operators.python_operator import PythonOperator# khai báo toán tử Python
from datetime import datetime, timedelta # dùng để thiết lập thời gian chạy DAG
import pandas as pd
from sqlalchemy import create_engine # dùng để tạo kết nối SQLAlchemy, dataframe chứa dữ liệu trung gian
from mysql_operator import MySQLOperators # dùng file đã viết trong plugins/mysql_operator.py
from postgresql_operator import PostgresOperators


def extract_and_load_to_staging(**kwargs):
    source_operator = MySQLOperators('mysql') # khởi tạo toán tử MySQL với kết nối có id 'mysql'( source dữ liệu)
    staging_operator = PostgresOperators('postgres') # khởi tạo toán tử PostgreSQL với kết nối có id 'postgres' (đích nạp dữ liệu)

    tables = [ # danh sách các bảng cần trích xuất và nạp
        "product_category_name_translation",
        "geolocation",
        "sellers",
        "customers",
        "products",
        "orders",
        "order_items",
        "payments",
        "order_reviews"
    ]

    for table in tables:
        # Trích xuất dữ liệu từ nguồn MySQL
        df = source_operator.get_data_to_pd(f"SELECT * FROM {table}")
        
        # Lưu dữ liệu thô vào schema public trong PostgreSQL
        staging_operator.save_data_to_postgres(
            df,
            f"stg_{table}",
            schema='staging',
            if_exists='replace'
        )
        
        print(f"Đã trích xuất và lưu bảng {table} từ MySQL vào PostgreSQL public")