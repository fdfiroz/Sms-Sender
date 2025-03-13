from flask import Flask, request, jsonify, render_template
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
    """Display the home page"""
    return render_template('index.html')

@app.route('/api/sms', methods=['GET', 'POST'])
def sms_endpoint():
    """
    Single endpoint for both SMS operations:
    - POST: Store a new SMS message in the database
    - GET: Retrieve all active SMS messages from the database
    """
    if request.method == 'POST':
        # Handle storing SMS in database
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
                    'phoneNumber': sms.phone_number,
                    'expiresAt': sms.expires_at.isoformat() + 'Z'
                }
            })
                
        except Exception as e:
            app.logger.error(f"Error storing SMS: {str(e)}")
            return jsonify({
                'status': 'error',
                'message': f"Error: {str(e)}"
            }), 500
    else:
        # Handle retrieving messages (GET)
        try:
            # Get all non-expired messages
            active_messages = SMSMessage.query.filter(
                SMSMessage.expires_at > datetime.utcnow()
            ).order_by(SMSMessage.received_at.desc()).all()
            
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

if __name__ == "__main__":
    # Start the scheduler in a separate thread
    scheduler.start()
    
    # Run the Flask app
    app.run(host="0.0.0.0", port=5000, debug=True)