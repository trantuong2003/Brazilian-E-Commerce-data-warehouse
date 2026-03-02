from airflow.hooks.mysql_hook import MySqlHook
from support_processing import TemplateOperatorDB
import logging
from contextlib import closing
import os

class MySQLOperatorDB:
    def _init__(self, mysql_conn_id='mysql_default'): 
        try :
            self.mysql_hook = MySqlHook(mysql_conn_id=mysql_conn_id)
            self.mysql_connection = self.mysql_hook.get_conn()
        except:
            logging.error("Failed to connect to MySQL database.")
    
    # /Thực thi câu SQL query trên MySQL và trả kết quả về dưới dạng pandas.DataFrame
    def get_data_to_pd (self, query = None):
        return self.mysql_hook.get_pandas_df(sql=query)
    

    # Chạy câu SQL query trên MySQL và trả kết quả về dạng danh sách các bản ghi (list of tuples)
    def get_records (self,query ):
        return self.mysql.hook.get_pandas_records(sql=query)
    
    def exute_query (self, query ):# Thực thi câu SQL query trên MySQL
        try:
            cursor = self.mysql_connection.cursor()
            cursor.excute(query)
            self.mysql_connection.commit()
        except:
            logging.eror("Failed to execute query on MySQL database.")

    def insert_datafarm_into_table (self,table_name, data_frame, data, chunk_size=100000):#chen dữ liệu từ pandas.DataFrame vào bảng MySQL
        query = TemplateOperatorDB(table_name).create_query_insert_into(dataframe)
        try:
            with closing(self.mysql_connection) as connection:#đóng kết nối sau khi hoàn thành
                if self.mysqlhook.supports_autocommit:
                    self.mysqlhook.set_autocommit(connection, False)
                connection.commit()
                with closing(connection.cursor()) as cur:
                    for i in range(0, len(data), chunk_size):
                        partitioned_data = data[i:i + chunk_size]# cắt dữ liệu thành các phần nhỏ theo chunk_size
                        lst = []
                        for row in partitioned_data:#chuẩn hóa dữ liệu trước khi chèn vào bảng
                            sub_lst = []
                            for cell in row:
                                sub_lst.append(self.mysqlhook.serialize_cell(cell, connection))
                            lst.append(sub_lst)
                        values = tuple(lst)# chuyển đổi danh sách con thành tuple
                        num_records = len(values)
                        cur.executemany(query, values)
                        print(f'merged or updated {num_records} records')
                        connection.commit()
                connection.commit()
        except:
            logging.error("Failed to execute query {query}.")


    def delete_records_in_table (self, table_name, key_field, values):#Xóa các bản ghi trong bảng MySQL dựa trên danh sách giá trị của trường khóa chính
        query = TemplateOperatorDB(table_name).create_delete_query(key_field, values)

        try:
            with closing(self.mysql_connection) as connection:
                if self.mysqlhook.supports_autocommit:
                    self.mysqlhook.set_autocommit(connection, False)
                connection.commit()
                with closing(connection.cursor()) as cur:
                    lst = []
                    for cell in values:
                        lst.append(self.mysqlhook.serialize_cell(cell, connection))
                    del_values = tuple(lst)
                    cur.executemany(query, del_values)
                    num_records = len(del_values)
                    print(f'deleted {num_records} records')
                    connection.commit()
                connection.commit()
        except:
            logging.error(f"Failed to execute delete query {query}.")

    
    def insert_data_into_table (self,table_name, data, create_table_like=""):#create_table_like là bangr mẫu để tạo bảng nếu bảng chưa tồn tại
        if create_table_like !="":
            create_tbl_query = f"CREATE TABLE IF NOT EXISTS {table_name} LIKE {create_table_like};"
            connection = self.mysql_connection
            cur = connection.cursor()
            cur.execute(create_tbl_query)
            connection.commit()
        try:
            self.mysqlhook.insert_rows(table_name, data)
        except:
            logging.error(f"Failed to insert data into table {table_name}.")


    def remove_table_if_exists (self, table_name):
        try:
            remove_table =  f"DROP TABLE IF EXISTS {table_name};"
            cur = self.mysql_connection.cursor()
            cur.execute(remove_table)
            self.mysql_connection.commit()
        except:
            logging.error(f"Failed to drop table {table_name} if exists.")


    def truncate_all_data_from_table(self, table_name):#XÓA TẤT CẢ DỮ LIỆU trong bảng table_name nhưng KHÔNG xóa bảng
        try: 
            truncate_table = f"TRUNCATE TABLE {table_name};"
            cur = self.mysql_connection.cursor()
            cur.execute(truncate_table)
            self.mysql_connection.commit() 
        except:
            logging.error(f"Failed to truncate table {table_name}.")



            
    def dump_table_into_path(self, table_name):# dump dữ liệu từ bảng MySQL ra file txt trong đường dẫn được chỉ định bởi secure_file_priv
            try:
                priv = self.mysqlhook.get_first("SELECT @@global.secure_file_priv")
                if priv and priv[0]:
                    tbl_name = list(table_name)[0]
                    file_name = tbl_name.replace(".", "__")
                    self.mysqlhook.bulk_dump(tbl_name, os.path.join(priv[0], f"{file_name}.txt"))
                else:
                    logging.ERROR("missing priviledge")
            except:
                logging.ERROR(f"cant dump {table_name}")
    def load_data_into_table(self, table_name):# load dữ liệu từ file txt vào bảng MySQL từ đường dẫn được chỉ định bởi secure_file_priv
            try:
                priv = self.mysqlhook.get_first("SELECT @@global.secure_file_priv")
                if priv and priv[0]:
                    file_path = os.path.join(priv[0], "TABLES.txt")
                    load_data_into_tbl = f"LOAD DATA INFILE '{file_path}' INTO TABLE {table_name};"
                    cur = self.mysql_conn.cursor()
                    cur.execute(load_data_into_tbl)
                    self.mysql_conn.commit()
                else:
                    logging.ERROR("missing priviledge")
            except:
                logging.ERROR(f"cant load {table_name}")

