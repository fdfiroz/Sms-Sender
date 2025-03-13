from flask import Flask, render_template, request, jsonify, url_for, redirect
import os
import requests
import logging

# Configure logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")

# SMS Server URL
SMS_SERVER_URL = "http://localhost:8000"

@app.route('/')
def index():
    """Home page showing SMS interface"""
    return render_template('index.html')

@app.route('/send-sms', methods=['POST'])
def send_sms():
    """Handle SMS form submission"""
    try:
        phone_number = request.form.get('phone_number', '')
        message = request.form.get('message', '')
        sender = request.form.get('sender', '')
        
        if not phone_number or not message or not sender:
            return jsonify({
                'status': 'error',
                'message': 'All fields are required'
            }), 400
        
        # Prepare payload
        payload = {
            'message': message,
            'sender': sender,
            'timestamp': requests.get('https://worldtimeapi.org/api/ip').json()['datetime']
        }
        
        # Forward to SMS server
        response = requests.post(
            f"{SMS_SERVER_URL}/send/{phone_number}",
            json=payload
        )
        
        if response.status_code == 200:
            return jsonify({
                'status': 'success',
                'message': 'SMS sent successfully',
                'data': response.json()
            })
        else:
            return jsonify({
                'status': 'error',
                'message': response.json().get('message', 'Failed to send SMS')
            }), response.status_code
            
    except Exception as e:
        app.logger.error(f"Error sending SMS: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f"Error: {str(e)}"
        }), 500

@app.route('/messages')
def get_messages():
    """Get all active SMS messages"""
    try:
        response = requests.get(f"{SMS_SERVER_URL}/messages")
        if response.status_code == 200:
            return jsonify(response.json())
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to retrieve messages',
                'error': response.json()
            }), response.status_code
    except Exception as e:
        app.logger.error(f"Error retrieving messages: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f"Error: {str(e)}"
        }), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)