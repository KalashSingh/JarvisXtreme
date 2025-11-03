# JARVIS_XTREME/modules/database_manager.py
import mysql.connector
from mysql.connector import Error
import config
import logging

def create_connection():
    """MySQL server se connection banata hai."""
    connection = None
    try:
        connection = mysql.connector.connect(
            host=config.DB_HOST,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            database=config.DB_NAME
        )
        logging.info("MySQL Database connection successful.")
    except Error as e:
        logging.error(f"Error connecting to MySQL Database: {e}")
        # Agar database exist nahi karta, toh try to connect without database name
        if e.errno == 1049: # Unknown database
            try:
                conn_root = mysql.connector.connect(
                    host=config.DB_HOST,
                    user=config.DB_USER,
                    password=config.DB_PASSWORD
                )
                return conn_root # Return connection to create DB
            except Error as conn_e:
                logging.error(f"Failed to connect to root for DB creation: {conn_e}")
                return None
        return None
    return connection

def setup_database():
    """Database aur tables ko initialize karta hai."""
    conn = create_connection()
    if conn is None:
        logging.error("Database connection failed. Cannot setup tables.")
        return

    try:
        cursor = conn.cursor()
        # Check if the desired database exists and create if necessary
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {config.DB_NAME}")
        cursor.execute(f"USE {config.DB_NAME}")
        
        # Example table for clients
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS clients (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                age INT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
        logging.info("Database setup complete. 'clients' table verified.")
    except Error as e:
        logging.error(f"Error setting up database table: {e}")

def add_client(name, age):
    """Database mein naya client add karta hai."""
    conn = create_connection()
    if conn is None:
        return "Database connection fail ho gaya, sir."

    try:
        cursor = conn.cursor()
        cursor.execute(f"USE {config.DB_NAME}") # Select the database
        query = "INSERT INTO clients (name, age) VALUES (%s, %s)"
        cursor.execute(query, (name, age))
        conn.commit()
        cursor.close()
        conn.close()
        logging.info(f"Added client: {name}, Age: {age}")
        return f"Done, sir. Naya client '{name}' database mein add ho gaya hai."
    except Error as e:
        logging.error(f"Failed to add client: {e}")
        return f"Error: Client add nahi kar paaya. {e}"

def get_client_info(name):
    """Database se client ki info laata hai."""
    conn = create_connection()
    if conn is None:
        return "Database connection fail ho gaya, sir."

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(f"USE {config.DB_NAME}") # Select the database
        query = "SELECT name, age FROM clients WHERE name LIKE %s"
        cursor.execute(query, (f"%{name}%",))
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        if results:
            logging.info(f"Found {len(results)} clients matching '{name}'.")
            response = f"Sir, '{name}' ke liye yeh results mile hain:\n"
            for row in results:
                response += f"- {row['name']}, Age: {row['age']}\n"
            return response
        else:
            logging.info(f"No client found for '{name}'.")
            return f"Sir, database mein '{name}' naam ka koi client nahi mila."
    except Error as e:
        logging.error(f"Failed to fetch client: {e}")
        return f"Error: Client data fetch nahi kar paaya. {e}"