from pymongo import MongoClient
import mysql.connector
from mysql.connector import Error
import logging
import os
import config  # Import config to access DB credentials

# Set up logging
if not os.path.exists('logs'):
    os.makedirs('logs')

logger = logging.getLogger("database")
logger.setLevel(logging.INFO)
if not logger.handlers:
    file_handler = logging.FileHandler('logs/database.log')
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

# --- 1. MongoDB Function (Save Results) ---
def save_to_db(data):
    """Saves the interview transcript and feedback to MongoDB."""
    try:
        client = MongoClient(config.MONGO_URI)
        db = client[config.DB_NAME]
        collection = db[config.COLLECTION_NAME]
        collection.insert_one(data)
        logger.info("Data saved to MongoDB successfully.")
        client.close()
    except Exception as e:
        logger.error(f"Error saving data to MongoDB: {e}")

# --- 2. MySQL Function (Fetch User Email) ---
def get_user_details(user_id):
    """
    Connects to MySQL and fetches 'email' and 'username' for the given user_id.
    Required for sending the feedback email.
    """
    connection = None
    try:
        connection = mysql.connector.connect(
            host=config.MYSQL_HOST,
            port=config.MYSQL_PORT,
            user=config.MYSQL_USER,
            password=config.MYSQL_PASSWORD,
            database=config.MYSQL_USER_DB_NAME
        )
        
        if connection.is_connected():
            cursor = connection.cursor(dictionary=True)
            
            # Checks the 'users' table. Adjust table name if yours is different.
            query = "SELECT email, username FROM users WHERE id = %s"
            
            cursor.execute(query, (user_id,))
            result = cursor.fetchone()
            
            if result:
                logger.info(f"MySQL: Found details for User {user_id}")
                return {
                    'email': result['email'],
                    'name': result['username']
                }
            else:
                logger.warning(f"MySQL: User ID {user_id} not found in database.")
                return None

    except Error as e:
        logger.error(f"MySQL Connection Error: {e}")
        return None
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()