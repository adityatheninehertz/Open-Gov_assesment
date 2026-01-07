================================================================================
WEATHER MONITORING SYSTEM FOR PUBLIC WORKS DEPARTMENT
================================================================================

OVERVIEW
--------
This application fetches daily weather data (temperature, rainfall, snowfall)
for a specified location and stores it in a MongoDB database. It's designed
for Public Works Department Supervisors to make informed decisions about
deploying work crews for storm drain maintenance.

FEATURES
--------
✓ Daily weather data collection via Visual Crossing Weather API
✓ Stores: date, max/min temperature (°F), rainfall (inches), snowfall (inches)
✓ Configurable location (latitude/longitude)
✓ MongoDB database storage with automatic indexing
✓ Comprehensive error logging
✓ Rate limiting to prevent API spam
✓ Can run via scheduler or OS cron job
✓ Test mode to verify setup

REQUIREMENTS
------------
- Python 3.7 or higher
- Visual Crossing Weather API key (Free tier)
- MongoDB database (Atlas or local)
- Internet connection

QUICK START GUIDE
-----------------

1. INSTALL DEPENDENCIES
   Run: pip install -r requirements.txt

2. CONFIGURE THE APPLICATION
   Create a file named ".env" in the project directory and copy the contents
   from "env_template.txt". Then update the following values:

   WEATHER_API_KEY=<your_visual_crossing_api_key>
   LOCATION_LATITUDE=<your_latitude>
   LOCATION_LONGITUDE=<your_longitude>
   LOCATION_NAME=<your_location_name>
   MONGODB_URI=<your_mongodb_connection_string>

   Example for San Francisco:
   LOCATION_LATITUDE=37.7749
   LOCATION_LONGITUDE=-122.4194
   LOCATION_NAME=San Francisco Public Works

3. GET YOUR API KEY
   - Go to: https://www.visualcrossing.com/weather-api
   - Sign up for a free account
   - Copy your API key
   - Paste it into the .env file

4. TEST YOUR SETUP
   Run: python main.py test
   
   This will verify:
   - Configuration is valid
   - API key works
   - Database connection is successful

5. COLLECT WEATHER DATA (ONE-TIME)
   Run: python main.py
   
   This fetches weather data for today and saves it to the database.

6. RUN DAILY SCHEDULER (RECOMMENDED)
   Run: python scheduler.py
   
   This starts a background service that automatically collects weather data
   daily at the configured time (default: 09:00 AM).
   
   Press Ctrl+C to stop the scheduler.

ALTERNATIVE: USE OS SCHEDULER
-----------------------------
Instead of running scheduler.py, you can use your operating system's scheduler:

LINUX/MAC (cron):
  1. Open crontab: crontab -e
  2. Add this line (runs daily at 9 AM):
     0 9 * * * cd /path/to/project && /usr/bin/python3 main.py

WINDOWS (Task Scheduler):
  1. Open Task Scheduler
  2. Create Basic Task
  3. Set trigger: Daily at 9:00 AM
  4. Action: Start a program
  5. Program: python.exe
  6. Arguments: main.py
  7. Start in: <project directory path>

CONFIGURATION OPTIONS
---------------------
Edit the .env file to customize:

WEATHER_API_KEY       - Your Visual Crossing API key (required)
LOCATION_LATITUDE     - Latitude of monitoring location (required)
LOCATION_LONGITUDE    - Longitude of monitoring location (required)
LOCATION_NAME         - Friendly name for the location
MONGODB_URI           - MongoDB connection string (required)
DATABASE_NAME         - Name of the database (default: weather_monitoring)
COLLECTION_NAME       - Name of the collection (default: weather_data)
DAILY_RUN_TIME        - Time to run daily (format: HH:MM, default: 09:00)
LOG_LEVEL             - Logging level (DEBUG, INFO, WARNING, ERROR)
LOG_FILE              - Log file name (default: weather_monitor.log)

DATABASE SCHEMA
---------------
Each weather record contains:
- date: Date of the weather data (YYYY-MM-DD)
- max_temp_f: Maximum temperature in Fahrenheit
- min_temp_f: Minimum temperature in Fahrenheit
- rainfall_inches: Total rainfall in inches
- snowfall_inches: Total snowfall in inches
- location: Coordinates (latitude,longitude)
- location_name: Friendly location name
- retrieved_at: Timestamp when data was fetched
- saved_at: Timestamp when data was saved to database

LOGGING
-------
All operations are logged to:
- Console (INFO level and above)
- Log file (DEBUG level and above, default: weather_monitor.log)

Log entries include:
- Timestamp
- Log level (DEBUG, INFO, WARNING, ERROR)
- Message
- Stack traces for errors

ERROR HANDLING
--------------
The application handles:
- Network connectivity issues
- API rate limiting (429 errors)
- Invalid API keys (401 errors)
- Database connection failures
- Invalid configuration
- Timeout errors

All errors are logged with detailed information for troubleshooting.

RATE LIMITING
-------------
To prevent API spam and preserve your free tier quota:
- Minimum 1 second between API requests
- Recommended to run only once per day
- Test mode makes only one API call
- Duplicate data is handled (no double-charging)

TROUBLESHOOTING
---------------

Problem: "Configuration validation failed"
Solution: Check your .env file exists and all required fields are filled

Problem: "Invalid API key"
Solution: Verify your API key is correct at visualcrossing.com

Problem: "Failed to connect to MongoDB"
Solution: Check your MongoDB URI and network connection

Problem: "Rate limit exceeded"
Solution: Wait before making another request; review DAILY_RUN_TIME

Problem: No data appears in database
Solution: Check the log file for errors; run "python main.py test"

ARCHITECTURE NOTES
------------------

WHY THIS ARCHITECTURE?
The application is designed with separation of concerns:
- config.py: Centralized configuration management
- logger.py: Consistent logging across modules
- weather_service.py: API interaction layer
- database.py: Data persistence layer
- main.py: Business logic orchestration
- scheduler.py: Task scheduling

This modular design allows:
- Easy testing of individual components
- Simple configuration changes without code modification
- Flexible deployment (scheduler vs cron)
- Future enhancements without major refactoring

TECHNOLOGY CHOICES
------------------

Python: Chosen for rapid development, excellent libraries, and supervisor
        familiarity with scripting languages

Visual Crossing API: Reliable free tier (1000 requests/day), comprehensive
                    weather data, simple REST API

MongoDB: Flexible schema for weather data, easy cloud hosting via Atlas,
         good for time-series data, simple Python integration

python-dotenv: Industry standard for configuration management

schedule library: Simple, Pythonic task scheduling

requests library: Robust HTTP client with excellent error handling

UX CONSIDERATIONS
-----------------
- Simple .env file for non-technical users
- Helpful error messages in plain English
- Test mode to verify setup before running
- Comprehensive logging for troubleshooting
- One command to run: "python main.py" or "python scheduler.py"
- No code changes needed for different locations

DEVELOPMENT & TESTING PLAN
--------------------------

TESTING STEPS:
1. Unit test each module independently
2. Test with invalid API key (should fail gracefully)
3. Test with invalid database URI (should fail gracefully)
4. Test with invalid coordinates (should validate)
5. Test rate limiting (rapid consecutive calls)
6. Test duplicate data handling
7. Integration test full workflow
8. Test scheduler for 24-hour period

FUTURE ENHANCEMENTS:
- Web dashboard for viewing historical data
- Alert system for severe weather conditions
- Multiple location monitoring
- Data export functionality (CSV, Excel)
- Email notifications
- Weather trend analysis
- API endpoint for crew deployment system integration

SUPPORT
-------
For issues or questions, review:
1. Log file (weather_monitor.log)
2. Run test mode: python main.py test
3. Check Visual Crossing API status
4. Verify MongoDB Atlas connectivity

PROJECT STRUCTURE
-----------------
.
├── config.py           # Configuration management
├── logger.py           # Logging setup
├── weather_service.py  # Weather API client
├── database.py         # MongoDB operations
├── main.py             # Main application logic
├── scheduler.py        # Daily scheduler
├── requirements.txt    # Python dependencies
├── env_template.txt    # Configuration template
├── README.txt          # This file
└── .env                # Your configuration (create this)

VERSION INFORMATION
-------------------
Application Version: 1.0.0
Python: 3.7+
API: Visual Crossing Weather API v1
Database: MongoDB 4.0+

================================================================================

