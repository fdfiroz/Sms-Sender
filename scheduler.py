import threading
import time
import logging
import os
import requests
from datetime import datetime

# Configure logging with a more detailed format
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("sms_scheduler")

class ExpiryScheduler:
    """
    A simple scheduler to clean up expired SMS messages periodically
    """
    def __init__(self, interval=60):
        """
        Initialize the scheduler
        :param interval: Time in seconds between cleanup tasks (default: 60)
        """
        self.interval = interval
        self.running = False
        self.thread = None
        
    def start(self):
        """Start the scheduler thread"""
        if self.running:
            logger.warning("Scheduler is already running")
            return
            
        self.running = True
        self.thread = threading.Thread(target=self._run)
        self.thread.daemon = True  # Thread will exit when main program exits
        self.thread.start()
        logger.info(f"Expiry scheduler started. Will run every {self.interval} seconds")
        
    def stop(self):
        """Stop the scheduler thread"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("Expiry scheduler stopped")
        
    def _run(self):
        """Main scheduler loop to run the cleanup task"""
        while self.running:
            try:
                self._cleanup_expired_messages()
            except Exception as e:
                logger.error(f"Error in cleanup task: {str(e)}")
                
            # Sleep for the specified interval
            time.sleep(self.interval)
            
    def _cleanup_expired_messages(self):
        """Call the cleanup API endpoint to remove expired messages"""
        logger.info("Running scheduled cleanup of expired messages...")
        try:
            response = requests.post("http://localhost:5000/api/sms/cleanup")
            if response.status_code == 200:
                data = response.json()
                count = data.get('count', 0)
                if count > 0:
                    logger.info(f"Cleaned up {count} expired messages")
                else:
                    logger.info("No expired messages to clean up")
            else:
                logger.warning(f"Cleanup request failed: {response.status_code}")
        except requests.RequestException as e:
            logger.error(f"Error making cleanup request: {str(e)}")

# Instantiate the scheduler
scheduler = ExpiryScheduler(interval=60)