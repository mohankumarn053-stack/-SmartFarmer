import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'smartfarmer-super-secret-key-2026'
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Default to SQLite for zero-setup portability.
    # To use MySQL, set USE_MYSQL = True and configure the MySQL parameters.
    USE_MYSQL = False
    
    # SQLite Database URI
    SQLITE_DB_PATH = os.path.join(BASE_DIR, 'smartfarmer.db')
    
    # MySQL Database Config (Optional)
    MYSQL_CONFIG = {
        'host': os.environ.get('MYSQL_HOST', 'localhost'),
        'user': os.environ.get('MYSQL_USER', 'root'),
        'password': os.environ.get('MYSQL_PASSWORD', ''),
        'database': os.environ.get('MYSQL_DATABASE', 'smartfarmer_db'),
        'port': int(os.environ.get('MYSQL_PORT', 3306))
    }
    
    # Upload folder for leaf disease images
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max
