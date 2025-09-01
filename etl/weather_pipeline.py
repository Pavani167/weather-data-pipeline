"""
Main ETL pipeline for weather data collection and processing.
Orchestrates extraction, transformation, and loading of weather data.
"""
import os
import sys
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from etl.data_extractor import WeatherAPIExtractor
from etl.data_transformer import WeatherDataTransformer
from etl.data_loader import WeatherDataLoader
from config.database import DatabaseManager
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
def setup_logging():
    """Set up logging configuration."""
    log_dir = project_root / 'logs'
    log_dir.mkdir(exist_ok=True)
    
    log_level = os.getenv('LOG_LEVEL', 'INFO')
    
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / 'etl.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

logger = logging.getLogger(__name__)


class WeatherETLPipeline:
    """Main ETL pipeline orchestrator."""
    
    def __init__(self):
        self.extractor = WeatherAPIExtractor()
        self.transformer = WeatherDataTransformer()
        self.loader = WeatherDataLoader()
        self.cities = self._get_cities_config()
        
    def _get_cities_config(self) -> List[Dict[str, str]]:
        """Get cities configuration from environment or database."""
        # First try to get from environment variable
        cities_env = os.getenv('CITIES', '')
        if cities_env:
            city_names = [city.strip() for city in cities_env.split(',')]
            return [{'name': city} for city in city_names if city]
            
        # Default cities if no configuration found
        return [
            {'name': 'London', 'country_code': 'GB'},
            {'name': 'New York', 'country_code': 'US'},
            {'name': 'Tokyo', 'country_code': 'JP'},
            {'name': 'Mumbai', 'country_code': 'IN'},
            {'name': 'Sydney', 'country_code': 'AU'}
        ]
        
    def run_pipeline(self) -> Dict[str, any]:
        """Run the complete ETL pipeline."""
        pipeline_start = datetime.now()
        logger.info("Starting weather data ETL pipeline")
        
        try:
            # Step 1: Extract data
            logger.info("Step 1: Extracting weather data from API")
            raw_weather_data = self.extract_weather_data()
            
            if not raw_weather_data:
                logger.error("No weather data extracted. Pipeline aborted.")
                return self._create_result_summary(False, 0, 0, "No data extracted")
                
            logger.info(f"Extracted {len(raw_weather_data)} weather records")
            
            # Step 2: Transform data
            logger.info("Step 2: Transforming and validating weather data")
            transformed_data = self.transform_weather_data(raw_weather_data)
            
            if not transformed_data:
                logger.error("No valid data after transformation. Pipeline aborted.")
                return self._create_result_summary(False, len(raw_weather_data), 0, 
                                                 "All records failed validation")
                
            logger.info(f"Transformed {len(transformed_data)} valid weather records")
            
            # Step 3: Load data
            logger.info("Step 3: Loading weather data to database")
            load_result = self.load_weather_data(transformed_data)
            
            # Calculate execution time
            execution_time = (datetime.now() - pipeline_start).total_seconds()
            
            # Create summary
            success = load_result['inserted'] > 0
            result = self._create_result_summary(
                success, 
                len(raw_weather_data), 
                load_result['inserted'],
                f"Pipeline completed in {execution_time:.2f} seconds"
            )
            
            if success:
                logger.info(f"ETL pipeline completed successfully: {load_result['inserted']} records loaded")
            else:
                logger.error("ETL pipeline failed: No records were loaded")
                
            return result
            
        except Exception as e:
            execution_time = (datetime.now() - pipeline_start).total_seconds()
            error_msg = f"ETL pipeline failed after {execution_time:.2f} seconds: {e}"
            logger.error(error_msg)
            return self._create_result_summary(False, 0, 0, error_msg)
            
    def extract_weather_data(self) -> List[Dict]:
        """Extract weather data from API."""
        try:
            # Test API connection first
            if not self.extractor.test_api_connection():
                raise Exception("API connection test failed")
                
            # Extract weather data for all configured cities
            raw_data = self.extractor.get_multiple_cities_weather(
                self.cities, 
                delay_between_requests=1.0
            )
            
            return raw_data
            
        except Exception as e:
            logger.error(f"Data extraction failed: {e}")
            raise
            
    def transform_weather_data(self, raw_data: List[Dict]) -> List[Dict]:
        """Transform and validate weather data."""
        try:
            # Transform and validate
            transformed_data = self.transformer.transform_batch(raw_data)
            
            # Log validation summary
            validation_summary = self.transformer.get_validation_summary()
            if validation_summary['has_errors']:
                logger.warning(f"Validation errors: {validation_summary['total_errors']}")
                
            return transformed_data
            
        except Exception as e:
            logger.error(f"Data transformation failed: {e}")
            raise
            
    def load_weather_data(self, transformed_data: List[Dict]) -> Dict[str, int]:
        """Load transformed data to database."""
        try:
            # Prepare data for database insertion
            db_records = self.transformer.prepare_for_database(transformed_data)
            
            # Load data using batch processing
            batch_size = int(os.getenv('ETL_BATCH_SIZE', 100))
            load_result = self.loader.load_weather_data_batch(db_records, batch_size)
            
            return load_result
            
        except Exception as e:
            logger.error(f"Data loading failed: {e}")
            raise
            
    def _create_result_summary(self, success: bool, extracted: int, 
                             loaded: int, message: str) -> Dict[str, any]:
        """Create pipeline execution result summary."""
        return {
            'success': success,
            'timestamp': datetime.now().isoformat(),
            'records_extracted': extracted,
            'records_loaded': loaded,
            'success_rate': (loaded / extracted * 100) if extracted > 0 else 0,
            'message': message
        }


def main():
    """Main function to run the ETL pipeline."""
    setup_logging()
    
    try:
        pipeline = WeatherETLPipeline()
        result = pipeline.run_pipeline()
        
        # Print summary
        print("\n" + "="*50)
        print("WEATHER ETL PIPELINE SUMMARY")
        print("="*50)
        print(f"Success: {result['success']}")
        print(f"Records Extracted: {result['records_extracted']}")
        print(f"Records Loaded: {result['records_loaded']}")
        print(f"Success Rate: {result['success_rate']:.1f}%")
        print(f"Message: {result['message']}")
        print("="*50)
        
        # Exit with appropriate code
        sys.exit(0 if result['success'] else 1)
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
