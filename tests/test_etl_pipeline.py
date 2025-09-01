"""
Unit tests for weather data ETL pipeline components.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from etl.data_extractor import WeatherDataExtractor
from etl.data_transformer import WeatherDataTransformer
from etl.data_loader import WeatherDataLoader


class TestWeatherDataExtractor(unittest.TestCase):
    """Test cases for WeatherDataExtractor."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.extractor = WeatherDataExtractor()
        
    @patch('etl.data_extractor.requests.get')
    def test_extract_weather_data_success(self, mock_get):
        """Test successful weather data extraction."""
        # Mock API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'name': 'London',
            'sys': {'country': 'GB'},
            'coord': {'lat': 51.5074, 'lon': -0.1278},
            'main': {
                'temp': 15.5,
                'feels_like': 14.2,
                'humidity': 65,
                'pressure': 1013.25
            },
            'weather': [{
                'main': 'Clouds',
                'description': 'scattered clouds'
            }],
            'wind': {'speed': 3.5, 'deg': 180},
            'visibility': 10000,
            'dt': 1609459200
        }
        mock_get.return_value = mock_response
        
        result = self.extractor.extract_weather_data('London')
        
        self.assertIsNotNone(result)
        self.assertEqual(result['city'], 'London')
        self.assertEqual(result['temperature'], 15.5)
        
    @patch('etl.data_extractor.requests.get')
    def test_extract_weather_data_api_error(self, mock_get):
        """Test API error handling."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        result = self.extractor.extract_weather_data('InvalidCity')
        
        self.assertIsNone(result)


class TestWeatherDataTransformer(unittest.TestCase):
    """Test cases for WeatherDataTransformer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.transformer = WeatherDataTransformer()
        
    def test_transform_valid_data(self):
        """Test transformation of valid weather data."""
        raw_data = {
            'city': 'London',
            'country': 'GB',
            'latitude': 51.5074,
            'longitude': -0.1278,
            'temperature': 15.5,
            'feels_like': 14.2,
            'humidity': 65,
            'pressure': 1013.25,
            'weather_condition': 'Clouds',
            'weather_description': 'scattered clouds',
            'wind_speed': 3.5,
            'wind_direction': 180,
            'visibility': 10000,
            'timestamp': datetime.now()
        }
        
        result = self.transformer.transform_weather_data(raw_data)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['city'], 'London')
        self.assertEqual(result['temperature'], 15.5)
        
    def test_transform_invalid_data(self):
        """Test transformation with invalid data."""
        invalid_data = {
            'city': 'London',
            'temperature': 'invalid',  # Invalid temperature
            'humidity': 150  # Invalid humidity (>100)
        }
        
        result = self.transformer.transform_weather_data(invalid_data)
        
        self.assertIsNone(result)


class TestWeatherDataLoader(unittest.TestCase):
    """Test cases for WeatherDataLoader."""
    
    def setUp(self):
        """Set up test fixtures."""
        with patch('etl.data_loader.DatabaseManager'):
            self.loader = WeatherDataLoader()
            
    @patch('etl.data_loader.DatabaseManager')
    def test_load_weather_data_success(self, mock_db_manager):
        """Test successful data loading."""
        mock_db_instance = Mock()
        mock_db_manager.return_value = mock_db_instance
        mock_db_instance.execute_many.return_value = 1
        
        loader = WeatherDataLoader()
        
        weather_data = [{
            'city': 'London',
            'country': 'GB',
            'temperature': 15.5,
            'humidity': 65,
            'pressure': 1013.25,
            'weather_condition': 'Clouds',
            'timestamp': datetime.now()
        }]
        
        result = loader.load_weather_data(weather_data)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['records_loaded'], 1)


if __name__ == '__main__':
    unittest.main()
