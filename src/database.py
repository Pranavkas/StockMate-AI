import os
import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv

load_dotenv()

class DatabasePool:
    _pool = None
    
    @classmethod
    def get_connection(cls):
        if cls._pool is None:
            cls._pool = pooling.MySQLConnectionPool(
                pool_name="valura_pool",
                pool_size=5,
                host=os.getenv('MYSQL_HOST', 'localhost'),
                user=os.getenv('MYSQL_USER', 'root'),
                password=os.getenv('MYSQL_PASSWORD', ''),
                database=os.getenv('MYSQL_DATABASE', 'valura_ai_portfolio'),
                port=int(os.getenv('MYSQL_PORT', 3306))
            )
        return cls._pool.get_connection()

def execute_query(query, params=None, fetch_one=False, fetch_all=False, commit=False):
    conn = DatabasePool.get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        if fetch_one:
            result = cursor.fetchone()
        elif fetch_all:
            result = cursor.fetchall()
        else:
            result = None
        
        if commit:
            conn.commit()
            result = cursor.lastrowid
        
        return result
    finally:
        cursor.close()
        conn.close()

def test_connection():
    try:
        result = execute_query("SELECT 1 as test", fetch_one=True)
        print("[SUCCESS] Database connection successful!")
        return True
    except Exception as e:
        print(f"[ERROR] Database connection failed: {e}")
        return False

if __name__ == "__main__":
    test_connection()
