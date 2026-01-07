"""
Database operations for weather data storage using MongoDB.
"""
from pymongo import MongoClient, ASCENDING
from pymongo.errors import ConnectionFailure, DuplicateKeyError
from typing import Dict, Optional, List
from datetime import datetime
from logger import setup_logger

logger = setup_logger(__name__)

class WeatherDatabase:
    """MongoDB database client for weather data"""
    
    def __init__(self, mongodb_uri: str, database_name: str, collection_name: str):
        """
        Initialize database connection.
        
        Args:
            mongodb_uri: MongoDB connection URI
            database_name: Name of the database
            collection_name: Name of the collection
        """
        self.mongodb_uri = mongodb_uri
        self.database_name = database_name
        self.collection_name = collection_name
        self.client = None
        self.db = None
        self.collection = None
    
    def connect(self) -> bool:
        """
        Establish connection to MongoDB.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            logger.info("Connecting to MongoDB...")
            self.client = MongoClient(
                self.mongodb_uri,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000
            )
            
            # Test connection
            self.client.admin.command('ping')
            
            self.db = self.client[self.database_name]
            self.collection = self.db[self.collection_name]
            
            # Create indexes for efficient querying
            self._create_indexes()
            
            logger.info(f"Successfully connected to MongoDB database: {self.database_name}")
            return True
            
        except ConnectionFailure as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            return False
            
        except Exception as e:
            logger.error(f"Unexpected error connecting to database: {e}", exc_info=True)
            return False
    
    def _create_indexes(self):
        """Create indexes for efficient querying"""
        try:
            # Create unique compound index on location and date
            self.collection.create_index(
                [("location", ASCENDING), ("date", ASCENDING)],
                unique=True,
                name="location_date_unique"
            )
            logger.info("Database indexes created/verified")
        except Exception as e:
            logger.warning(f"Could not create indexes: {e}")
    
    def save_weather_data(self, weather_data: Dict) -> bool:
        """
        Save weather data to the database.
        
        Args:
            weather_data: Dictionary containing weather information
            
        Returns:
            True if save successful, False otherwise
        """
        if self.collection is None:
            logger.error("Database not connected. Cannot save data.")
            return False
        
        try:
            # Add timestamp for record keeping
            weather_data['saved_at'] = datetime.utcnow()
            
            # Insert or update (upsert) based on location and date
            result = self.collection.update_one(
                {
                    'location': weather_data['location'],
                    'date': weather_data['date']
                },
                {'$set': weather_data},
                upsert=True
            )
            
            if result.upserted_id:
                logger.info(f"New weather record inserted for {weather_data['location']} on {weather_data['date']}")
            elif result.modified_count > 0:
                logger.info(f"Weather record updated for {weather_data['location']} on {weather_data['date']}")
            else:
                logger.info(f"Weather record already exists and unchanged for {weather_data['location']} on {weather_data['date']}")
            
            return True
            
        except DuplicateKeyError:
            logger.warning(f"Duplicate weather record for {weather_data.get('location')} on {weather_data.get('date')}")
            return False
            
        except Exception as e:
            logger.error(f"Error saving weather data: {e}", exc_info=True)
            return False
    
    def get_latest_record(self, location: str) -> Optional[Dict]:
        """
        Get the most recent weather record for a location.
        
        Args:
            location: Location string
            
        Returns:
            Dictionary containing weather data or None if not found
        """
        if self.collection is None:
            logger.error("Database not connected.")
            return None
        
        try:
            record = self.collection.find_one(
                {'location': location},
                sort=[('date', -1)]
            )
            return record
        except Exception as e:
            logger.error(f"Error retrieving latest record: {e}")
            return None
    
    def get_records_by_date_range(self, location: str, start_date: str, end_date: str) -> List[Dict]:
        """
        Get weather records for a location within a date range.
        
        Args:
            location: Location string
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            List of weather records
        """
        if self.collection is None:
            logger.error("Database not connected.")
            return []
        
        try:
            records = list(self.collection.find(
                {
                    'location': location,
                    'date': {'$gte': start_date, '$lte': end_date}
                },
                sort=[('date', ASCENDING)]
            ))
            return records
        except Exception as e:
            logger.error(f"Error retrieving records by date range: {e}")
            return []
    
    def disconnect(self):
        """Close database connection"""
        if self.client:
            try:
                self.client.close()
                logger.info("Database connection closed")
            except Exception as e:
                logger.error(f"Error closing database connection: {e}")
    
    def test_connection(self) -> bool:
        """
        Test database connectivity.
        
        Returns:
            True if connection works, False otherwise
        """
        if self.client is None:
            return False
        
        try:
            self.client.admin.command('ping')
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False