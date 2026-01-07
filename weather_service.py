"""
Weather service client for Visual Crossing Weather API.
Handles API calls and data extraction with rate limiting protection.
"""
import requests
import time
from datetime import datetime
from typing import Dict, Optional
from logger import setup_logger

logger = setup_logger(__name__)

class WeatherService:
    """Client for Visual Crossing Weather API"""
    
    def __init__(self, api_key: str, base_url: str):
        """
        Initialize weather service client.
        
        Args:
            api_key: Visual Crossing API key
            base_url: Base URL for the API
        """
        self.api_key = api_key
        self.base_url = base_url
        self.last_request_time = 0
        self.min_request_interval = 1.0  # Minimum 1 second between requests to avoid spam
    
    def _rate_limit(self):
        """Implement rate limiting to avoid API spam"""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        
        if time_since_last_request < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last_request
            logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f} seconds")
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def get_weather_data(self, location: str, date: Optional[str] = None) -> Optional[Dict]:
        """
        Fetch weather data for a specific location and date.
        
        Args:
            location: Location string (e.g., "37.7749,-122.4194")
            date: Date in YYYY-MM-DD format (defaults to today)
            
        Returns:
            Dictionary containing weather data or None if request fails
        """
        self._rate_limit()
        
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        # Construct API URL
        url = f"{self.base_url}/{location}/{date}"
        
        params = {
            'key': self.api_key,
            'unitGroup': 'us',  # US units (Fahrenheit, inches)
            'include': 'days',
            'elements': 'datetime,tempmax,tempmin,precip,snow'
        }
        
        try:
            logger.info(f"Fetching weather data for {location} on {date}")
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract the day data
            if 'days' in data and len(data['days']) > 0:
                day_data = data['days'][0]
                
                weather_record = {
                    'date': day_data.get('datetime'),
                    'max_temp_f': day_data.get('tempmax'),
                    'min_temp_f': day_data.get('tempmin'),
                    'rainfall_inches': day_data.get('precip', 0.0),
                    'snowfall_inches': day_data.get('snow', 0.0),
                    'location': location,
                    'retrieved_at': datetime.utcnow().isoformat()
                }
                
                logger.info(f"Successfully retrieved weather data: {weather_record}")
                return weather_record
            else:
                logger.error("No day data found in API response")
                return None
                
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                logger.error("Rate limit exceeded. Consider reducing request frequency.")
            elif e.response.status_code == 401:
                logger.error("Invalid API key. Please check your configuration.")
            else:
                logger.error(f"HTTP error occurred: {e}")
            return None
            
        except requests.exceptions.Timeout:
            logger.error("Request timed out. Weather service may be unavailable.")
            return None
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error occurred: {e}")
            return None
            
        except Exception as e:
            logger.error(f"Unexpected error fetching weather data: {e}", exc_info=True)
            return None
    
    def test_connection(self) -> bool:
        """
        Test API connection and key validity.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Try a simple request with minimal data
            url = f"{self.base_url}/37.7749,-122.4194/today"
            params = {
                'key': self.api_key,
                'include': 'days',
                'elements': 'datetime'
            }
            
            self._rate_limit()
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            logger.info("Weather API connection test successful")
            return True
            
        except Exception as e:
            logger.error(f"Weather API connection test failed: {e}")
            return False

