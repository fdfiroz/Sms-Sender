# SMS Forwarding API

A lightweight REST API for SMS message handling built with Flask and PostgreSQL. The service stores SMS messages for 10 minutes and automatically deletes them afterward.

## System Architecture

The system consists of two main components:

1. **Flask REST API** - Provides endpoints for sending and retrieving SMS messages.

2. **Automatic Cleanup Scheduler** - Background process that removes expired messages every 60 seconds.

## API Endpoints

### SMS Message Endpoints

#### Create SMS Message

```
POST /api/sms
Content-Type: application/json

{
  "phone_number": "9876543210",
  "message": "Your message content here",
  "sender": "+1234567890"
}
```

**Required Fields:**
- `phone_number`: The recipient's phone number
- `message`: The SMS message content
- `sender`: The sender's identifier

**Success Response:**
```json
{
  "status": "success",
  "message": "SMS stored successfully",
  "data": {
    "id": 123,
    "phoneNumber": "9876543210",
    "receivedAt": "2025-03-13T13:20:54.551Z",
    "expiresAt": "2025-03-13T13:30:54.551Z"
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

#### Get All Active SMS Messages

```
GET /api/sms
```

You can filter messages by phone number:
```
GET /api/sms?phone_number=9876543210
```

**Success Response:**
```json
{
  "status": "success",
  "count": 1,
  "data": [
    {
      "id": 123,
      "phoneNumber": "9876543210",
      "message": {
        "message": "Test message content",
        "sender": "+1234567890",
        "timestamp": "2025-03-13T13:20:54.518Z"
      },
      "receivedAt": "2025-03-13T13:20:54.551Z",
      "expiresAt": "2025-03-13T13:30:54.551Z"
    }
  ]
}
```

#### Get Specific SMS Message by ID

```
GET /api/sms/123
```

**Success Response:**
```json
{
  "status": "success",
  "data": {
    "id": 123,
    "phoneNumber": "9876543210",
    "message": {
      "message": "Test message content",
      "sender": "+1234567890",
      "timestamp": "2025-03-13T13:20:54.518Z"
    },
    "receivedAt": "2025-03-13T13:20:54.551Z",
    "expiresAt": "2025-03-13T13:30:54.551Z"
  }
}
```

**Error Response (Message Not Found):**
```json
{
  "status": "error",
  "message": "SMS message with ID 123 not found"
}
```

## Features

- JSON payload validation
- PostgreSQL database storage with 10-minute expiration
- Automatic deletion of expired messages via scheduled task
- Comprehensive error handling
- RESTful API for sending and retrieving messages

## Technical Details

- Flask API Port: 5000
- Message Format: JSON with required fields (phone_number, message, sender)
- Timestamp Format: ISO 8601 (e.g., "2025-03-13T13:08:54.518817Z")
- Message Expiration: 10 minutes after receipt
- Cleanup Frequency: Every 60 seconds

## Testing

You can test the API using curl commands:

```bash
# Send an SMS
curl -X POST http://localhost:5000/api/sms \
-H "Content-Type: application/json" \
-d '{
  "phone_number": "9876543210",
  "message": "Test message from API",
  "sender": "+1234567890"
}'

# Get all active messages
curl http://localhost:5000/api/sms

# Get messages for a specific phone number
curl http://localhost:5000/api/sms?phone_number=9876543210

# Get a specific message by ID
curl http://localhost:5000/api/sms/1
```

## Administrative API

The system includes an administrative endpoint for cleanup operations:

```
POST /api/sms/cleanup
```

This endpoint is called automatically by the scheduler every 60 seconds to remove expired messages. It returns the number of messages that were deleted.

## Error Handling

All API endpoints follow a consistent error response format:

```json
{
  "status": "error",
  "message": "Detailed error description"
}
```

Common HTTP status codes:
- 200: Success
- 400: Bad request (missing or invalid parameters)
- 404: Resource not found
- 500: Server error