import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'university_materials_management_secret_key_2024'
    
    DB_HOST = 'localhost'
    DB_PORT = 3306
    DB_USER = 'root'
    DB_PASSWORD = '111111'
    DB_NAME = 'university_materials'
    
    @staticmethod
    def get_db_uri():
        return f"mysql+pymysql://{Config.DB_USER}:{Config.DB_PASSWORD}@{Config.DB_HOST}:{Config.DB_PORT}/{Config.DB_NAME}?charset=utf8mb4"
