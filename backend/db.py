import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost:3306",
        user="root",
        password="Sim@12345678",
        database="library_db"
    )
