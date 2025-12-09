#config.py
import os
from dotenv import load_dotenv
 
# Load .env file
load_dotenv()

QWEN_API_KEY = os.getenv("QWEN_API_KEY")
QWEN_BASE_URL = os.getenv("QWEN_BASE_URL")

OPENAI_API_KEY= os.getenv("OPENAI_API_KEY")
#API_URL = "http://192.168.1.100:5000/text"
#API_KEY = "my_secure_api_key"
    
#MONGO_URI = "mongodb://localhost:27017/"
MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = "visa_application"
COLLECTION_NAME = "user_responses"


# Email configuration
MAIL_SERVER = os.getenv("MAIL_SERVER")
MAIL_PORT= int(os.getenv("MAIL_PORT",587))
MAIL_USERNAME = os.getenv("MAIL_USERNAME")
MAIL_PASSWORD= os.getenv("MAIL_PASSWORD")

# --- MySQL (User Data) ---
MYSQL_HOST = os.getenv("MYSQL_HOST")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))
MYSQL_USER = os.getenv("MYSQL_USER")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")

# This is NOT in your .env snippet, so provide a sensible default
MYSQL_USER_DB_NAME = os.getenv("MYSQL_USER_DB_NAME", "Interviewer_database")