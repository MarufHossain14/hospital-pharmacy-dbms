# db.py
import mysql.connector

def get_connection():
    """
    Returns a new MySQL connection.
    Update host, user, password, and database to match your setup.
    """
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="******",
        database="hospital_pharmacy",
        autocommit=True
    )
    return conn
