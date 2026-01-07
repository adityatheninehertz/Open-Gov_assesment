"""
Scheduler for running weather data collection daily.
This can be used as an alternative to OS-based schedulers like cron.
"""
import schedule
import time
import signal
import sys
from config import Config
from logger import setup_logger
from main import collect_weather_data

logger = setup_logger('scheduler')

# Flag for graceful shutdown
shutdown_flag = False

def signal_handler(signum, frame):
    """Handle shutdown signals gracefully"""
    global shutdown_flag
    logger.info(f"Received signal {signum}. Initiating graceful shutdown...")
    shutdown_flag = True

def scheduled_job():
    """Wrapper function for the scheduled job"""
    logger.info("Scheduled job triggered")
    try:
        collect_weather_data()
    except Exception as e:
        logger.error(f"Error in scheduled job: {e}", exc_info=True)

def run_scheduler():
    """
    Run the scheduler that executes weather data collection daily.
    """
    # Register signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Validate configuration
    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    
    # Schedule the job
    daily_time = Config.DAILY_RUN_TIME
    schedule.every().day.at(daily_time).do(scheduled_job)
    
    logger.info("=" * 60)
    logger.info("Weather Data Collection Scheduler Started")
    logger.info(f"Scheduled to run daily at {daily_time}")
    logger.info("Press Ctrl+C to stop")
    logger.info("=" * 60)
    
    # Run once immediately on startup (optional - can be commented out)
    logger.info("Running initial data collection...")
    scheduled_job()
    
    # Main scheduler loop
    while not shutdown_flag:
        try:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
        except Exception as e:
            logger.error(f"Error in scheduler loop: {e}", exc_info=True)
            time.sleep(60)
    
    logger.info("Scheduler stopped")

if __name__ == '__main__':
    run_scheduler()

