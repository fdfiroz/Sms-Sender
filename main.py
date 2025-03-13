from flask import Flask, request, jsonify
import os
import logging
from datetime import datetime
from models import db, SMSMessage

# Configure logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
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

# GET endpoint to retrieve all SMS messages
@app.route('/api/sms', methods=['GET'])
def get_messages():
    """Retrieve all active SMS messages from the database"""
    try:
        # Get query parameters
        phone_filter = request.args.get('phone_number')
        
        # Start with base query for non-expired messages
        query = SMSMessage.query.filter(
            SMSMessage.expires_at > datetime.utcnow()
        )
        
        # Apply phone filter if provided
        if phone_filter:
            query = query.filter(SMSMessage.phone_number == phone_filter)
            
        # Get results ordered by most recent first
        active_messages = query.order_by(SMSMessage.received_at.desc()).all()
        
        return jsonify({
            'status': 'success',
            'count': len(active_messages),
            'data': [message.to_dict() for message in active_messages]
        })
    except Exception as e:
        app.logger.error(f"Error retrieving messages: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f"Error: {str(e)}"
        }), 500

# POST endpoint to create a new SMS message
@app.route('/api/sms', methods=['POST'])
def create_message():
    """Store a new SMS message in the database"""
    try:
        data = request.json
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'Request body is required and must be JSON'
            }), 400
            
        phone_number = data.get('phone_number')
        message = data.get('message')
        sender = data.get('sender')
        
        if not phone_number or not message or not sender:
            return jsonify({
                'status': 'error',
                'message': 'phone_number, message, and sender are all required fields'
            }), 400
        
        # Basic validation
        if not isinstance(phone_number, str) or not phone_number.strip():
            return jsonify({
                'status': 'error',
                'message': 'phone_number must be a non-empty string'
            }), 400
            
        if not isinstance(message, str) or not message.strip():
            return jsonify({
                'status': 'error',
                'message': 'message must be a non-empty string'
            }), 400
            
        if not isinstance(sender, str) or not sender.strip():
            return jsonify({
                'status': 'error',
                'message': 'sender must be a non-empty string'
            }), 400
        
        # Create timestamp in ISO 8601 format
        timestamp = datetime.utcnow().isoformat() + 'Z'
        
        # Create and save new SMS message to database
        sms = SMSMessage.create_message(
            phone_number=phone_number,
            message_content=message,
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
        app.logger.error(f"Error storing SMS: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f"Error: {str(e)}"
        }), 500

# GET endpoint to retrieve a specific SMS message by ID
@app.route('/api/sms/<int:message_id>', methods=['GET'])
def get_message_by_id(message_id):
    """Retrieve a specific SMS message by its ID"""
    try:
        # Find the message
        message = SMSMessage.query.get(message_id)
        
        if not message:
            return jsonify({
                'status': 'error',
                'message': f'SMS message with ID {message_id} not found'
            }), 404
            
        # Check if the message has expired
        if message.expires_at <= datetime.utcnow():
            return jsonify({
                'status': 'error',
                'message': f'SMS message with ID {message_id} has expired'
            }), 404
            
        return jsonify({
            'status': 'success',
            'data': message.to_dict()
        })
    except Exception as e:
        app.logger.error(f"Error retrieving message {message_id}: {str(e)}")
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