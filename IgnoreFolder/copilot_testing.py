import sqlite3
from typing import Any, List, Tuple
import psycopg2
import pyodbc

class Database:
    def __init__(self, db_type: str, db_name: str, user: str = '', password: str = '', host: str = '', port: str = ''):
        self.db_type = db_type
        self.db_name = db_name
        self.user = user
        self.password = password
        self.host = host
        self.port = port
        self.connection = None
        self.cursor = None
        self.connect()

    def connect(self):
        try:
            if self.db_type == 'sqlite':
                self.connection = sqlite3.connect(self.db_name)
            elif self.db_type == 'mysql':
                import mysql.connector
                self.connection = mysql.connector.connect(
                    user=self.user,
                    password=self.password,
                    host=self.host,
                    port=self.port,
                    database=self.db_name
                )
            elif self.db_type == 'postgres':
                self.connection = psycopg2.connect(
                    dbname=self.db_name,
                    user=self.user,
                    password=self.password,
                    host=self.host,
                    port=self.port
                )
            elif self.db_type == 'mssql':
                connection_string = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={self.host},{self.port};DATABASE={self.db_name};UID={self.user};PWD={self.password}"
                self.connection = pyodbc.connect(connection_string)
            else:
                raise ValueError("Unsupported database type")
            self.cursor = self.connection.cursor()
        except Exception as e:
            print(f"Error connecting to database: {e}")

    def execute_query(self, query: str, params: Tuple = ()):
        try:
            self.cursor.execute(query, params)
            self.connection.commit()
        except Exception as e:
            print(f"Error executing query: {e}")

    def fetch_all(self, query: str, params: Tuple = ()) -> List[Tuple[Any]]:
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error fetching data: {e}")
            return []

    def fetch_one(self, query: str, params: Tuple = ()) -> Tuple[Any]:
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchone()
        except Exception as e:
            print(f"Error fetching data: {e}")
            return None

    def insert(self, table: str, columns: List[str], values: List[Any]):
        try:
            columns_str = ', '.join(columns)
            placeholders = ', '.join(['%s' if self.db_type in ['mysql', 'postgres'] else '?' for _ in values])
            query = f"INSERT INTO {table} ({columns_str}) VALUES ({placeholders})"
            self.execute_query(query, tuple(values))
        except Exception as e:
            print(f"Error inserting data: {e}")

    def update(self, table: str, updates: dict, condition: str, condition_params: Tuple):
        try:
            set_clause = ', '.join([f"{col} = %s" if self.db_type in ['mysql', 'postgres'] else f"{col} = ?" for col in updates.keys()])
            query = f"UPDATE {table} SET {set_clause} WHERE {condition}"
            self.execute_query(query, tuple(updates.values()) + condition_params)
        except Exception as e:
            print(f"Error updating data: {e}")

    def delete(self, table: str, condition: str, condition_params: Tuple):
        try:
            query = f"DELETE FROM {table} WHERE {condition}"
            self.execute_query(query, condition_params)
        except Exception as e:
            print(f"Error deleting data: {e}")

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()