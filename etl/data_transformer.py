"""
Data transformation module for weather data pipeline.
Handles data validation, cleaning, and formatting.
"""
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, ValidationError, Field, validator

logger = logging.getLogger(__name__)


class WeatherDataModel(BaseModel):
    """Pydantic model for weather data validation."""
    
    city: str = Field(..., min_length=1, max_length=100)
    country: Optional[str] = Field(None, max_length=10)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    temperature: float = Field(..., ge=-100, le=100)
    feels_like: Optional[float] = Field(None, ge=-100, le=100)
    humidity: int = Field(..., ge=0, le=100)
    pressure: float = Field(..., ge=800, le=1200)
    weather_condition: str = Field(..., min_length=1, max_length=50)
    weather_description: Optional[str] = Field(None, max_length=100)
    wind_speed: Optional[float] = Field(None, ge=0, le=200)
    wind_direction: Optional[int] = Field(None, ge=0, le=360)
    visibility: Optional[float] = Field(None, ge=0)
    uv_index: Optional[float] = Field(None, ge=0, le=15)
    timestamp: int = Field(..., gt=0)
    
    @validator('city')
    def validate_city(cls, v):
        return v.strip().title()
        
    @validator('country')
    def validate_country(cls, v):
        if v:
            return v.strip().upper()
        return v
        
    @validator('weather_condition')
    def validate_weather_condition(cls, v):
        return v.strip().title()
        
    @validator('weather_description')
    def validate_weather_description(cls, v):
        if v:
            return v.strip().lower()
        return v


class WeatherDataTransformer:
    """Weather data transformation and validation class."""
    
    def __init__(self):
        self.validation_errors = []
        
    def transform_weather_record(self, raw_data: Dict) -> Optional[Dict]:
        """
        Transform and validate a single weather record.
        
        Args:
            raw_data: Raw weather data dictionary
            
        Returns:
            Validated and transformed data or None if validation fails
        """
        try:
            # Handle timestamp conversion
            if isinstance(raw_data.get('timestamp'), int):
                # Unix timestamp - convert to datetime
                timestamp_dt = datetime.fromtimestamp(raw_data['timestamp'])
            else:
                # Use current timestamp if not provided
                timestamp_dt = datetime.now()
                raw_data['timestamp'] = int(timestamp_dt.timestamp())
            
            # Validate using Pydantic model
            validated_data = WeatherDataModel(**raw_data)
            
            # Convert to dictionary with additional fields
            transformed_data = validated_data.dict()
            transformed_data['timestamp_dt'] = timestamp_dt
            
            return transformed_data
            
        except ValidationError as e:
            error_msg = f"Validation error for {raw_data.get('city', 'unknown')}: {e}"
            logger.error(error_msg)
            self.validation_errors.append(error_msg)
            return None
            
        except Exception as e:
            error_msg = f"Transformation error for {raw_data.get('city', 'unknown')}: {e}"
            logger.error(error_msg)
            self.validation_errors.append(error_msg)
            return None
            
    def transform_batch(self, raw_data_list: List[Dict]) -> List[Dict]:
        """
        Transform and validate a batch of weather records.
        
        Args:
            raw_data_list: List of raw weather data dictionaries
            
        Returns:
            List of validated and transformed data
        """
        transformed_data = []
        self.validation_errors = []  # Reset errors for new batch
        
        for raw_data in raw_data_list:
            transformed_record = self.transform_weather_record(raw_data)
            if transformed_record:
                transformed_data.append(transformed_record)
                
        success_rate = len(transformed_data) / len(raw_data_list) * 100 if raw_data_list else 0
        logger.info(f"Transformed {len(transformed_data)} out of {len(raw_data_list)} records "
                   f"(Success rate: {success_rate:.1f}%)")
        
        if self.validation_errors:
            logger.warning(f"Encountered {len(self.validation_errors)} validation errors")
            
        return transformed_data
        
    def prepare_for_database(self, transformed_data: List[Dict]) -> List[tuple]:
        """
        Prepare transformed data for database insertion.
        
        Args:
            transformed_data: List of validated weather data dictionaries
            
        Returns:
            List of tuples ready for database insertion
        """
        db_records = []
        
        for record in transformed_data:
            db_tuple = (
                record['city'],
                record['country'],
                record['latitude'],
                record['longitude'],
                record['temperature'],
                record['feels_like'],
                record['humidity'],
                record['pressure'],
                record['weather_condition'],
                record['weather_description'],
                record['wind_speed'],
                record['wind_direction'],
                record['visibility'],
                record['uv_index'],
                record['timestamp_dt']
            )
            db_records.append(db_tuple)
            
        return db_records
        
    def get_validation_summary(self) -> Dict[str, Any]:
        """
        Get summary of validation results.
        
        Returns:
            Dictionary with validation statistics
        """
        return {
            'total_errors': len(self.validation_errors),
            'error_messages': self.validation_errors,
            'has_errors': len(self.validation_errors) > 0
        }
