"""
Data loading module for weather data pipeline.
Handles database insertion, error handling, and logging.
"""
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from config.database import DatabaseManager

logger = logging.getLogger(__name__)


class WeatherDataLoader:
    """Weather data loader for MySQL database."""
    
    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        self.db_manager = db_manager or DatabaseManager()
        self.insert_query = """
        INSERT INTO weather_data (
            city, country, latitude, longitude, temperature, feels_like,
            humidity, pressure, weather_condition, weather_description,
            wind_speed, wind_direction, visibility, uv_index, timestamp
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
    def load_weather_data(self, weather_records: List[tuple]) -> Dict[str, int]:
        """
        Load weather data into database.
        
        Args:
            weather_records: List of weather data tuples
            
        Returns:
            Dictionary with loading statistics
        """
        if not weather_records:
            logger.warning("No weather records to load")
            return {'inserted': 0, 'failed': 0}
            
        try:
            # Log ETL job start
            job_id = self._log_etl_start('weather_data_load', len(weather_records))
            
            # Insert weather data
            rows_inserted = self.db_manager.execute_many(self.insert_query, weather_records)
            
            # Log ETL job success
            self._log_etl_end(job_id, 'SUCCESS', rows_inserted, 0)
            
            logger.info(f"Successfully loaded {rows_inserted} weather records")
            
            return {'inserted': rows_inserted, 'failed': 0}
            
        except Exception as e:
            logger.error(f"Error loading weather data: {e}")
            
            # Log ETL job failure
            if 'job_id' in locals():
                self._log_etl_end(job_id, 'FAILED', 0, len(weather_records), str(e))
            
            return {'inserted': 0, 'failed': len(weather_records)}
            
    def load_weather_data_batch(self, weather_records: List[tuple], 
                               batch_size: int = 100) -> Dict[str, int]:
        """
        Load weather data in batches for better performance.
        
        Args:
            weather_records: List of weather data tuples
            batch_size: Number of records per batch
            
        Returns:
            Dictionary with loading statistics
        """
        total_inserted = 0
        total_failed = 0
        
        # Process in batches
        for i in range(0, len(weather_records), batch_size):
            batch = weather_records[i:i + batch_size]
            batch_num = i // batch_size + 1
            total_batches = (len(weather_records) + batch_size - 1) // batch_size
            
            logger.info(f"Processing batch {batch_num}/{total_batches} ({len(batch)} records)")
            
            result = self.load_weather_data(batch)
            total_inserted += result['inserted']
            total_failed += result['failed']
            
        logger.info(f"Batch loading completed: {total_inserted} inserted, {total_failed} failed")
        
        return {'inserted': total_inserted, 'failed': total_failed}
        
    def cleanup_old_data(self, days_to_keep: int = 365) -> int:
        """
        Clean up old weather data beyond retention period.
        
        Args:
            days_to_keep: Number of days of data to retain
            
        Returns:
            Number of records deleted
        """
        query = """
        DELETE FROM weather_data 
        WHERE timestamp < DATE_SUB(NOW(), INTERVAL %s DAY)
        """
        
        try:
            job_id = self._log_etl_start('weather_data_cleanup', 0)
            
            rows_deleted = self.db_manager.execute_query(query, (days_to_keep,))
            
            self._log_etl_end(job_id, 'SUCCESS', 0, 0, f"Deleted {rows_deleted} old records")
            
            logger.info(f"Cleaned up {rows_deleted} old weather records (older than {days_to_keep} days)")
            return rows_deleted
            
        except Exception as e:
            logger.error(f"Error cleaning up old weather data: {e}")
            
            if 'job_id' in locals():
                self._log_etl_end(job_id, 'FAILED', 0, 0, str(e))
            
            return 0
            
    def _log_etl_start(self, job_name: str, record_count: int) -> int:
        """Log ETL job start and return job ID."""
        query = """
        INSERT INTO etl_logs (job_name, status, start_time, records_processed)
        VALUES (%s, 'STARTED', %s, %s)
        """
        
        start_time = datetime.now()
        
        try:
            self.db_manager.execute_query(query, (job_name, start_time, record_count))
            
            # Get the job ID
            job_id_query = "SELECT LAST_INSERT_ID() as job_id"
            result = self.db_manager.execute_query(job_id_query, fetch=True)
            
            job_id = result[0]['job_id'] if result else None
            logger.info(f"Started ETL job '{job_name}' with ID {job_id}")
            
            return job_id
            
        except Exception as e:
            logger.error(f"Error logging ETL job start: {e}")
            return None
            
    def _log_etl_end(self, job_id: int, status: str, records_processed: int, 
                     records_failed: int, error_message: str = None):
        """Log ETL job completion."""
        if not job_id:
            return
            
        query = """
        UPDATE etl_logs 
        SET status = %s, end_time = %s, records_processed = %s, 
            records_failed = %s, error_message = %s,
            execution_time_seconds = TIMESTAMPDIFF(SECOND, start_time, %s)
        WHERE id = %s
        """
        
        end_time = datetime.now()
        
        try:
            self.db_manager.execute_query(
                query, 
                (status, end_time, records_processed, records_failed, 
                 error_message, end_time, job_id)
            )
            
            logger.info(f"Completed ETL job ID {job_id} with status {status}")
            
        except Exception as e:
            logger.error(f"Error logging ETL job completion: {e}")
