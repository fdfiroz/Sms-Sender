"""
A simple migration script to add the 'read' column to the sms_messages table
"""
import psycopg2
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Run the migration
def add_read_column():
    try:
        logger.info("Running migration to add 'read' column...")
        # Connect directly to PostgreSQL
        conn = psycopg2.connect(os.environ.get("DATABASE_URL"))
        conn.autocommit = True
        
        # Create a cursor
        cur = conn.cursor()
        
        # Execute the SQL to add the column
        sql = "ALTER TABLE sms_messages ADD COLUMN IF NOT EXISTS read BOOLEAN DEFAULT FALSE"
        cur.execute(sql)
        
        # Close cursor and connection
        cur.close()
        conn.close()
        
        logger.info("Migration completed successfully.")
    except Exception as e:
        logger.error(f"Migration failed: {str(e)}")
        raise

if __name__ == "__main__":
    add_read_column()