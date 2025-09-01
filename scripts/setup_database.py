"""
Database setup script for weather data pipeline.
Initializes database schema and inserts default data.
"""
import os
import sys
import logging
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from config.database import DatabaseManager, DatabaseConfig

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def read_sql_file(file_path: str) -> str:
    """Read SQL file content."""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        logger.error(f"SQL file not found: {file_path}")
        raise
    except Exception as e:
        logger.error(f"Error reading SQL file {file_path}: {e}")
        raise


def execute_sql_script(db_manager: DatabaseManager, sql_content: str, script_name: str):
    """Execute SQL script with proper error handling."""
    try:
        # Split SQL content by semicolon and execute each statement
        statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
        
        for statement in statements:
            if statement:
                db_manager.execute_query(statement)
                
        logger.info(f"Successfully executed {script_name}")
        
    except Exception as e:
        logger.error(f"Error executing {script_name}: {e}")
        raise


def insert_default_cities(db_manager: DatabaseManager):
    """Insert default cities for weather tracking."""
    cities_data = [
        ('London', 'GB', 51.5074, -0.1278, 'Europe/London'),
        ('New York', 'US', 40.7128, -74.0060, 'America/New_York'),
        ('Tokyo', 'JP', 35.6762, 139.6503, 'Asia/Tokyo'),
        ('Mumbai', 'IN', 19.0760, 72.8777, 'Asia/Kolkata'),
        ('Sydney', 'AU', -33.8688, 151.2093, 'Australia/Sydney'),
        ('Paris', 'FR', 48.8566, 2.3522, 'Europe/Paris'),
        ('Berlin', 'DE', 52.5200, 13.4050, 'Europe/Berlin'),
        ('Singapore', 'SG', 1.3521, 103.8198, 'Asia/Singapore'),
        ('Dubai', 'AE', 25.2048, 55.2708, 'Asia/Dubai'),
        ('Toronto', 'CA', 43.6532, -79.3832, 'America/Toronto')
    ]
    
    insert_query = """
    INSERT IGNORE INTO cities (city_name, country_code, latitude, longitude, timezone)
    VALUES (%s, %s, %s, %s, %s)
    """
    
    try:
        rows_affected = db_manager.execute_many(insert_query, cities_data)
        logger.info(f"Inserted {rows_affected} default cities")
    except Exception as e:
        logger.error(f"Error inserting default cities: {e}")
        raise


def setup_database():
    """Main database setup function."""
    try:
        logger.info("Starting database setup...")
        
        # Initialize database manager
        db_manager = DatabaseManager()
        
        # Test connection
        if not db_manager.test_connection():
            logger.error("Database connection failed. Please check your configuration.")
            return False
            
        # Get SQL file paths
        sql_dir = project_root / 'sql'
        
        # Execute table creation script
        tables_sql = read_sql_file(sql_dir / 'create_tables.sql')
        execute_sql_script(db_manager, tables_sql, 'create_tables.sql')
        
        # Insert default cities
        insert_default_cities(db_manager)
        
        # Close connection
        db_manager.disconnect()
        
        logger.info("Database setup completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Database setup failed: {e}")
        return False


if __name__ == "__main__":
    success = setup_database()
    sys.exit(0 if success else 1)
