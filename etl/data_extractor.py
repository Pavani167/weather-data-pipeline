"""
Data extraction module for OpenWeatherMap API.
Handles API requests, rate limiting, and error handling.
"""
import os
import time
import logging
from typing import Dict, List, Optional
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class WeatherAPIExtractor:
    """OpenWeatherMap API data extractor."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('OPENWEATHER_API_KEY')
        self.base_url = "https://api.openweathermap.org/data/2.5"
        self.session = requests.Session()
        
        if not self.api_key:
            raise ValueError("OpenWeatherMap API key is required")
            
    def get_current_weather(self, city: str, country_code: str = None) -> Optional[Dict]:
        """
        Get current weather data for a city.
        
        Args:
            city: City name
            country_code: Optional country code (e.g., 'US', 'GB')
            
        Returns:
            Weather data dictionary or None if failed
        """
        try:
            # Construct location string
            location = f"{city},{country_code}" if country_code else city
            
            params = {
                'q': location,
                'appid': self.api_key,
                'units': 'metric'  # Celsius, m/s, hPa
            }
            
            url = f"{self.base_url}/weather"
            
            logger.info(f"Fetching weather data for {location}")
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Transform API response to our format
            weather_data = self._transform_weather_data(data)
            
            logger.info(f"Successfully fetched weather data for {location}")
            return weather_data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed for {city}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching weather for {city}: {e}")
            return None
            
    def get_multiple_cities_weather(self, cities: List[Dict[str, str]], 
                                  delay_between_requests: float = 1.0) -> List[Dict]:
        """
        Get weather data for multiple cities with rate limiting.
        
        Args:
            cities: List of city dictionaries with 'name' and optional 'country_code'
            delay_between_requests: Delay between API calls in seconds
            
        Returns:
            List of weather data dictionaries
        """
        weather_data_list = []
        
        for i, city_info in enumerate(cities):
            city_name = city_info.get('name')
            country_code = city_info.get('country_code')
            
            if not city_name:
                logger.warning(f"Skipping city with missing name: {city_info}")
                continue
                
            weather_data = self.get_current_weather(city_name, country_code)
            
            if weather_data:
                weather_data_list.append(weather_data)
            else:
                logger.warning(f"Failed to fetch weather data for {city_name}")
                
            # Rate limiting - avoid hitting API limits
            if i < len(cities) - 1:  # Don't sleep after the last request
                time.sleep(delay_between_requests)
                
        logger.info(f"Successfully fetched weather data for {len(weather_data_list)} out of {len(cities)} cities")
        return weather_data_list
        
    def _transform_weather_data(self, api_data: Dict) -> Dict:
        """
        Transform OpenWeatherMap API response to our internal format.
        
        Args:
            api_data: Raw API response data
            
        Returns:
            Transformed weather data dictionary
        """
        try:
            main = api_data.get('main', {})
            weather = api_data.get('weather', [{}])[0]
            wind = api_data.get('wind', {})
            coord = api_data.get('coord', {})
            sys = api_data.get('sys', {})
            
            transformed_data = {
                'city': api_data.get('name'),
                'country': sys.get('country'),
                'latitude': coord.get('lat'),
                'longitude': coord.get('lon'),
                'temperature': main.get('temp'),
                'feels_like': main.get('feels_like'),
                'humidity': main.get('humidity'),
                'pressure': main.get('pressure'),
                'weather_condition': weather.get('main'),
                'weather_description': weather.get('description'),
                'wind_speed': wind.get('speed'),
                'wind_direction': wind.get('deg'),
                'visibility': api_data.get('visibility'),
                'timestamp': api_data.get('dt'),  # Unix timestamp
                'uv_index': None  # Not available in current weather API
            }
            
            return transformed_data
            
        except Exception as e:
            logger.error(f"Error transforming weather data: {e}")
            raise
            
    def test_api_connection(self) -> bool:
        """
        Test API connection and key validity.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Test with a simple request to London
            result = self.get_current_weather("London", "GB")
            return result is not None
        except Exception as e:
            logger.error(f"API connection test failed: {e}")
            return False
            
    def __del__(self):
        """Close session on cleanup."""
        if hasattr(self, 'session'):
            self.session.close()
