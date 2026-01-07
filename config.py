"""
Configuration management for the weather monitoring application.
Loads settings from environment variables with validation.
"""
import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Application configuration class"""
    
    # Weather API Configuration
    WEATHER_API_KEY = os.getenv('WEATHER_API_KEY')
    WEATHER_API_BASE_URL = 'https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline'
    
    # Location Configuration
    LOCATION_LATITUDE = os.getenv('LOCATION_LATITUDE')
    LOCATION_LONGITUDE = os.getenv('LOCATION_LONGITUDE')
    LOCATION_NAME = os.getenv('LOCATION_NAME', 'Unknown Location')
    
    # MongoDB Configuration
    MONGODB_URI = os.getenv('MONGODB_URI')
    DATABASE_NAME = os.getenv('DATABASE_NAME', 'weather_monitoring')
    COLLECTION_NAME = os.getenv('COLLECTION_NAME', 'weather_data')
    
    # Scheduler Configuration
    DAILY_RUN_TIME = os.getenv('DAILY_RUN_TIME', '09:00')
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'weather_monitor.log')
    
    @classmethod
    def validate(cls):
        """Validate required configuration settings"""
        errors = []
        
        if not cls.WEATHER_API_KEY:
            errors.append("WEATHER_API_KEY is required")
        
        if not cls.LOCATION_LATITUDE:
            errors.append("LOCATION_LATITUDE is required")
        
        if not cls.LOCATION_LONGITUDE:
            errors.append("LOCATION_LONGITUDE is required")
        
        if not cls.MONGODB_URI:
            errors.append("MONGODB_URI is required")
        
        # Validate latitude and longitude are valid floats
        try:
            lat = float(cls.LOCATION_LATITUDE)
            if not -90 <= lat <= 90:
                errors.append("LOCATION_LATITUDE must be between -90 and 90")
        except (ValueError, TypeError):
            errors.append("LOCATION_LATITUDE must be a valid number")
        
        try:
            lon = float(cls.LOCATION_LONGITUDE)
            if not -180 <= lon <= 180:
                errors.append("LOCATION_LONGITUDE must be between -180 and 180")
        except (ValueError, TypeError):
            errors.append("LOCATION_LONGITUDE must be a valid number")
        
        if errors:
            raise ValueError("Configuration validation failed:\n" + "\n".join(f"  - {e}" for e in errors))
        
        return True
    
    @classmethod
    def get_location_string(cls):
        """Get formatted location string for API calls"""
        return f"{cls.LOCATION_LATITUDE},{cls.LOCATION_LONGITUDE}"

