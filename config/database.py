"""
Database configuration and connection management for weather data pipeline.
"""
import os
import logging
from typing import Optional
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class DatabaseConfig:
    """Database configuration class."""
    
    def __init__(self):
        self.host = os.getenv('DB_HOST', 'localhost')
        self.port = int(os.getenv('DB_PORT', 3306))
        self.database = os.getenv('DB_NAME', 'weather_data')
        self.user = os.getenv('DB_USER', 'root')
        self.password = os.getenv('DB_PASSWORD', '')
        
    def get_connection_params(self) -> dict:
        """Get database connection parameters."""
        return {
            'host': self.host,
            'port': self.port,
            'database': self.database,
            'user': self.user,
            'password': self.password,
            'charset': 'utf8mb4',
            'collation': 'utf8mb4_unicode_ci',
            'autocommit': False,
            'raise_on_warnings': True
        }


class DatabaseManager:
    """Database connection and operation manager."""
    
    def __init__(self, config: Optional[DatabaseConfig] = None):
        self.config = config or DatabaseConfig()
        self._connection: Optional[mysql.connector.MySQLConnection] = None
        
    def connect(self) -> mysql.connector.MySQLConnection:
        """Establish database connection."""
        try:
            if self._connection is None or not self._connection.is_connected():
                self._connection = mysql.connector.connect(**self.config.get_connection_params())
                logger.info("Successfully connected to MySQL database")
            return self._connection
        except Error as e:
            logger.error(f"Error connecting to MySQL database: {e}")
            raise
            
    def disconnect(self):
        """Close database connection."""
        if self._connection and self._connection.is_connected():
            self._connection.close()
            logger.info("MySQL database connection closed")
            
    def execute_query(self, query: str, params: tuple = None, fetch: bool = False):
        """Execute a database query."""
        try:
            connection = self.connect()
            cursor = connection.cursor(dictionary=True)
            
            cursor.execute(query, params)
            
            if fetch:
                result = cursor.fetchall()
                cursor.close()
                return result
            else:
                connection.commit()
                cursor.close()
                return cursor.rowcount
                
        except Error as e:
            logger.error(f"Error executing query: {e}")
            if self._connection:
                self._connection.rollback()
            raise
            
    def execute_many(self, query: str, data: list):
        """Execute query with multiple data sets."""
        try:
            connection = self.connect()
            cursor = connection.cursor()
            
            cursor.executemany(query, data)
            connection.commit()
            
            rows_affected = cursor.rowcount
            cursor.close()
            
            logger.info(f"Successfully inserted {rows_affected} records")
            return rows_affected
            
        except Error as e:
            logger.error(f"Error executing batch query: {e}")
            if self._connection:
                self._connection.rollback()
            raise
            
    def test_connection(self) -> bool:
        """Test database connection."""
        try:
            connection = self.connect()
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            logger.info("Database connection test successful")
            return True
        except Error as e:
            logger.error(f"Database connection test failed: {e}")
            return False
            
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()


def get_database_manager() -> DatabaseManager:
    """Factory function to get database manager instance."""
    return DatabaseManager()
