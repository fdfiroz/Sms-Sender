from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import logging
import json
from datetime import datetime
from models import db, SMSMessage

# Configure logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
# Enable CORS for all routes
CORS(app)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")

# Configure the database connection
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
# Initialize the database with the app
db.init_app(app)

# Create all database tables
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    """Simple health check endpoint"""
    return jsonify({
        'status': 'success',
        'message': 'SMS API is running',
        'version': '1.0.0'
    })

# General SMS endpoint to get all messages or create a new message
@app.route('/api/sms', methods=['GET', 'POST'])
def handle_all_messages():
    """Handle all SMS messages - GET retrieves unread messages by default, POST creates a new one"""
    try:
        # Handle GET request - retrieve unread messages by default
        if request.method == 'GET':
            # Check if we should include already read messages
            include_read = request.args.get('include_read', 'false').lower() == 'true'
            
            # Base query for non-expired messages
            query = SMSMessage.query.filter(SMSMessage.expires_at > datetime.utcnow())
            
            # If not including read messages, filter for unread only
            if not include_read:
                query = query.filter(SMSMessage.read == False)
                
            # Get messages ordered by most recent first
            messages = query.order_by(SMSMessage.received_at.desc()).all()
            
            # Prepare message data before marking as read
            message_dicts = [message.to_dict() for message in messages]
            
            # Mark messages as read
            for message in messages:
                message.mark_as_read()
            
            # Commit the changes to the database
            db.session.commit()
            
            return jsonify({
                'status': 'success',
                'count': len(messages),
                'data': message_dicts
            })
        
        # Handle POST request - create a new message
        elif request.method == 'POST':
            data = request.json
            if not data:
                return jsonify({
                    'status': 'error',
                    'message': 'Request body is required and must be JSON'
                }), 400
                
            # Extract phone number if provided, otherwise use a default
            phone_number = data.get('phone_number', 'default')
            
            # The entire JSON payload becomes the message content
            message_content = json.dumps(data)
            
            # Use default values for required fields if not provided
            sender = data.get('sender', 'system')
            
            # Create timestamp in ISO 8601 format
            timestamp = datetime.utcnow().isoformat() + 'Z'
            
            # Create and save new SMS message to database
            sms = SMSMessage.create_message(
                phone_number=phone_number,
                message_content=message_content,
                sender=sender,
                timestamp=timestamp
            )
            
            db.session.add(sms)
            db.session.commit()
            
            return jsonify({
                'status': 'success',
                'message': 'SMS stored successfully',
                'data': {
                    'id': sms.id,
                    'phoneNumber': sms.phone_number,
                    'receivedAt': sms.received_at.isoformat() + 'Z',
                    'expiresAt': sms.expires_at.isoformat() + 'Z'
                }
            })
            
    except Exception as e:
        app.logger.error(f"Error handling messages: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f"Error: {str(e)}"
        }), 500

# Dynamic route to handle SMS messages for specific phone numbers
@app.route('/api/sms/<phone_number>', methods=['GET', 'POST'])
def handle_sms_for_phone(phone_number):
    """Handle SMS messages for a specific phone number"""
    try:
        # Basic phone number validation
        if not phone_number or not isinstance(phone_number, str) or not phone_number.strip():
            return jsonify({
                'status': 'error',
                'message': 'Invalid phone number format'
            }), 400
            
        # Handle GET request - retrieve unread messages for this phone number
        if request.method == 'GET':
            # Check if we should include already read messages
            include_read = request.args.get('include_read', 'false').lower() == 'true'
            
            # Base query for non-expired messages for this phone number
            query = SMSMessage.query.filter(
                SMSMessage.phone_number == phone_number,
                SMSMessage.expires_at > datetime.utcnow()
            )
            
            # If not including read messages, filter for unread only
            if not include_read:
                query = query.filter(SMSMessage.read == False)
                
            # Get messages ordered by most recent first
            messages = query.order_by(SMSMessage.received_at.desc()).all()
            
            # Prepare message data before marking as read
            message_dicts = [message.to_dict() for message in messages]
            
            # Mark messages as read
            for message in messages:
                message.mark_as_read()
            
            # Commit the changes to the database
            db.session.commit()
            
            return jsonify({
                'status': 'success',
                'count': len(messages),
                'data': message_dicts
            })
            
        # Handle POST request - create a new message for this phone number
        elif request.method == 'POST':
            data = request.json
            if not data:
                return jsonify({
                    'status': 'error',
                    'message': 'Request body is required and must be JSON'
                }), 400
            
            # The entire JSON payload becomes the message content
            message_content = json.dumps(data)
            
            # Use default values for required fields if not provided
            sender = data.get('sender', 'system')
            
            # Create timestamp in ISO 8601 format
            timestamp = datetime.utcnow().isoformat() + 'Z'
            
            # Create and save new SMS message to database
            sms = SMSMessage.create_message(
                phone_number=phone_number,
                message_content=message_content,
                sender=sender,
                timestamp=timestamp
            )
            
            db.session.add(sms)
            db.session.commit()
            
            return jsonify({
                'status': 'success',
                'message': 'SMS stored successfully',
                'data': {
                    'id': sms.id,
                    'phoneNumber': sms.phone_number,
                    'receivedAt': sms.received_at.isoformat() + 'Z',
                    'expiresAt': sms.expires_at.isoformat() + 'Z'
                }
            })
    except Exception as e:
        app.logger.error(f"Error handling SMS for {phone_number}: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f"Error: {str(e)}"
        }), 500

# Add an endpoint to delete expired messages (for scheduled tasks)
@app.route('/api/sms/cleanup', methods=['POST'])
def cleanup_expired_messages():
    """Delete all expired SMS messages from the database"""
    try:
        # Find and delete all expired messages
        expired = SMSMessage.query.filter(
            SMSMessage.expires_at <= datetime.utcnow()
        ).all()
        
        count = len(expired)
        for msg in expired:
            db.session.delete(msg)
        
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': f'Deleted {count} expired message(s)',
            'count': count
        })
    except Exception as e:
        app.logger.error(f"Error cleaning up messages: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f"Error: {str(e)}"
        }), 500

from scheduler import scheduler

# Start the scheduler immediately when the module is imported
# This ensures it runs in all server environments (gunicorn, etc.)
scheduler.start()

if __name__ == "__main__":
    # Run the Flask app directly when run as a script
    app.run(host="0.0.0.0", port=5000, debug=True)