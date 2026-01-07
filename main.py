"""
Main application for weather monitoring system.
Fetches weather data and stores it in the database.
"""
import sys
from datetime import datetime
from config import Config
from logger import setup_logger
from weather_service import WeatherService
from database import WeatherDatabase

logger = setup_logger('weather_monitor')

def collect_weather_data():
    """
    Main function to collect weather data and store in database.
    This function should be called daily by the scheduler or cron job.
    """
    logger.info("=" * 60)
    logger.info("Starting weather data collection process")
    logger.info("=" * 60)
    
    try:
        # Validate configuration
        logger.info("Validating configuration...")
        Config.validate()
        logger.info("Configuration valid")
        
        # Initialize weather service
        logger.info("Initializing weather service...")
        weather_service = WeatherService(
            api_key=Config.WEATHER_API_KEY,
            base_url=Config.WEATHER_API_BASE_URL
        )
        
        # Initialize database
        logger.info("Initializing database connection...")
        database = WeatherDatabase(
            mongodb_uri=Config.MONGODB_URI,
            database_name=Config.DATABASE_NAME,
            collection_name=Config.COLLECTION_NAME
        )
        
        # Connect to database
        if not database.connect():
            logger.error("Failed to connect to database. Aborting.")
            return False
        
        # Get location
        location = Config.get_location_string()
        logger.info(f"Collecting weather data for location: {location} ({Config.LOCATION_NAME})")
        
        # Fetch weather data for today
        weather_data = weather_service.get_weather_data(location)
        
        if weather_data is None:
            logger.error("Failed to fetch weather data from API")
            database.disconnect()
            return False
        
        # Add location name to the record
        weather_data['location_name'] = Config.LOCATION_NAME
        
        # Save to database
        logger.info("Saving weather data to database...")
        success = database.save_weather_data(weather_data)
        
        if success:
            logger.info("Weather data successfully saved to database")
            logger.info(f"Summary - Date: {weather_data['date']}, "
                       f"Max Temp: {weather_data['max_temp_f']}°F, "
                       f"Min Temp: {weather_data['min_temp_f']}°F, "
                       f"Rainfall: {weather_data['rainfall_inches']}in, "
                       f"Snowfall: {weather_data['snowfall_inches']}in")
        else:
            logger.error("Failed to save weather data to database")
            database.disconnect()
            return False
        
        # Cleanup
        database.disconnect()
        logger.info("Weather data collection completed successfully")
        logger.info("=" * 60)
        return True
        
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return False
        
    except Exception as e:
        logger.error(f"Unexpected error during weather data collection: {e}", exc_info=True)
        return False

def test_setup():
    """
    Test the application setup including API and database connectivity.
    """
    logger.info("=" * 60)
    logger.info("Testing application setup")
    logger.info("=" * 60)
    
    all_tests_passed = True
    
    try:
        # Test 1: Configuration validation
        logger.info("Test 1: Validating configuration...")
        Config.validate()
        logger.info("✓ Configuration is valid")
        
    except ValueError as e:
        logger.error(f"✗ Configuration validation failed: {e}")
        all_tests_passed = False
        return False
    
    try:
        # Test 2: Weather API connectivity
        logger.info("Test 2: Testing weather API connectivity...")
        weather_service = WeatherService(
            api_key=Config.WEATHER_API_KEY,
            base_url=Config.WEATHER_API_BASE_URL
        )
        
        if weather_service.test_connection():
            logger.info("✓ Weather API connection successful")
        else:
            logger.error("✗ Weather API connection failed")
            all_tests_passed = False
        
    except Exception as e:
        logger.error(f"✗ Weather API test error: {e}")
        all_tests_passed = False
    
    try:
        # Test 3: Database connectivity
        logger.info("Test 3: Testing database connectivity...")
        database = WeatherDatabase(
            mongodb_uri=Config.MONGODB_URI,
            database_name=Config.DATABASE_NAME,
            collection_name=Config.COLLECTION_NAME
        )
        
        if database.connect():
            logger.info("✓ Database connection successful")
            database.disconnect()
        else:
            logger.error("✗ Database connection failed")
            all_tests_passed = False
        
    except Exception as e:
        logger.error(f"✗ Database test error: {e}")
        all_tests_passed = False
    
    logger.info("=" * 60)
    if all_tests_passed:
        logger.info("✓ All tests passed! Application is ready to run.")
    else:
        logger.error("✗ Some tests failed. Please check configuration and connectivity.")
    logger.info("=" * 60)
    
    return all_tests_passed

def main():
    """Main entry point for the application"""
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        # Run setup tests
        success = test_setup()
        sys.exit(0 if success else 1)
    else:
        # Run normal weather data collection
        success = collect_weather_data()
        sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()

