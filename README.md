# SMS Forwarding Service

A Node.js Express server that forwards SMS messages via dynamic URLs, stores them for 10 minutes, and automatically deletes them afterward.

## System Architecture

The system consists of two main components:

1. **SMS Forwarding Server (Node.js)** - Responsible for receiving, storing, and automatically deleting SMS messages after 10 minutes.

2. **API Gateway (Flask)** - Provides a simple API for sending and retrieving SMS messages.

## API Endpoints

### Single Endpoint for Both Operations

`/api/sms` - This endpoint supports both POST and GET methods.

#### Send SMS Message (POST)

```
POST /api/sms
Content-Type: application/json

{
  "phone_number": "01901324968",
  "message": "Your message content here",
  "sender": "+1234567890"
}
```

**Required Fields:**
- `phone_number`: The recipient's phone number (digits only)
- `message`: The SMS message content
- `sender`: The sender's identifier

**Success Response:**
```json
{
  "status": "success",
  "message": "SMS sent successfully",
  "data": {
    "phoneNumber": "01901324968",
    "expiresAt": "2025-03-13T13:18:54.551Z"
  }
}
```

**Error Response:**
```json
{
  "status": "error",
  "message": "Error description here"
}
```

#### Get All Active SMS Messages (GET)

```
GET /api/sms
```

**Success Response:**
```json
{
  "status": "success",
  "count": 1,
  "data": [
    {
      "phoneNumber": "01901324968",
      "message": {
        "message": "Test message from API",
        "sender": "+1234567890",
        "timestamp": "2025-03-13T13:08:54.518817Z"
      },
      "receivedAt": "2025-03-13T13:08:54.551Z",
      "expiresAt": "2025-03-13T13:18:54.551Z"
    }
  ]
}
```

## Features

- Dynamic URL routing based on phone numbers
- JSON payload validation
- In-memory message storage with 10-minute expiration
- Automatic deletion of expired messages
- Comprehensive error handling
- RESTful API for sending and retrieving messages

## Technical Details

- Node.js Server Port: 8000
- Flask API Gateway Port: 5000
- Message Format: JSON with required fields (message, sender, timestamp)
- Timestamp Format: ISO 8601 (e.g., "2025-03-13T13:08:54.518817Z")
- Phone Number Format: Digits only (no special characters)

## Testing

You can test the API using curl commands:

```bash
# Send an SMS
curl -X POST http://localhost:5000/api/sms \
-H "Content-Type: application/json" \
-d '{
  "phone_number": "01901324968",
  "message": "Test message from API",
  "sender": "+1234567890"
}'

# Get all active messages
curl http://localhost:5000/api/sms
```