import mysql.connector
from mysql.connector import Error
from config import settings

def get_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            database='agrodeetdb'
        )
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        raise

def execute_query(query, params=None, fetch_one=False, fetch_all=False, lastrowid=False):
    """
    Execute SQL query and return results
    """
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        cursor.execute(query, params or ())
        
        if fetch_one:
            result = cursor.fetchone()
        elif fetch_all:
            result = cursor.fetchall()
        elif lastrowid:
            result = cursor.lastrowid
        else:
            result = None
        
        connection.commit()
        return result
        
    except Error as e:
        connection.rollback()
        print(f"Database error: {e}")
        raise
    finally:
        cursor.close()
        connection.close()