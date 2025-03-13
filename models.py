from datetime import datetime, timedelta
import json
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)


class SMSMessage(db.Model):
    __tablename__ = 'sms_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    phone_number = db.Column(db.String(20), nullable=False, index=True)
    message_content = db.Column(db.Text, nullable=False)
    sender = db.Column(db.String(20), nullable=False)
    timestamp = db.Column(db.String(50), nullable=False)  # Store as ISO string
    received_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)
    read = db.Column(db.Boolean, default=False)  # Track if message has been read
    
    @classmethod
    def create_message(cls, phone_number, message_content, sender, timestamp):
        """Create a new SMS message with 10-minute expiration time"""
        now = datetime.utcnow()
        expires_at = now + timedelta(minutes=10)
        
        new_message = cls(
            phone_number=phone_number,
            message_content=message_content,
            sender=sender,
            timestamp=timestamp,
            received_at=now,
            expires_at=expires_at,
            read=False  # New messages are unread by default
        )
        
        return new_message
    
    def mark_as_read(self):
        """Mark this message as read"""
        self.read = True
        return self
    
    def to_dict(self):
        """Convert message to dictionary for JSON response"""
        # Try to parse the message content as JSON
        try:
            message_data = json.loads(self.message_content)
        except (json.JSONDecodeError, TypeError):
            # If it's not valid JSON, treat it as a string
            message_data = {'content': self.message_content}
            
        return {
            'id': self.id,
            'phoneNumber': self.phone_number,
            'message': message_data,
            'sender': self.sender,
            'timestamp': self.timestamp,
            'receivedAt': self.received_at.isoformat() + 'Z',
            'expiresAt': self.expires_at.isoformat() + 'Z',
            'read': self.read
        }