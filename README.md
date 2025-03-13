# SMS Forwarding API

A lightweight REST API for SMS message handling built with Flask and PostgreSQL. The service stores SMS messages for 10 minutes and automatically deletes them afterward.

## System Architecture

The system consists of two main components:

1. **Flask REST API** - Provides endpoints for sending and retrieving SMS messages.

2. **Automatic Cleanup Scheduler** - Background process that removes expired messages every 60 seconds.

## API Endpoints

### SMS Message Endpoints

#### General SMS Endpoint

The API provides a general endpoint for working with all SMS messages:

```
/api/sms
```

This endpoint supports both GET and POST methods:
- GET: Retrieve all active messages
- POST: Create a new message (requires phone_number in the JSON payload)

##### Get All Active SMS Messages

```
GET /api/sms
```

**Success Response:**
```json
{
  "status": "success",
  "count": 2,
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
    },
    {
      "id": 124,
      "phoneNumber": "5551234567",
      "message": {
        "message": "Another test message",
        "sender": "+9876543210",
        "timestamp": "2025-03-13T13:21:54.518Z"
      },
      "receivedAt": "2025-03-13T13:21:54.551Z",
      "expiresAt": "2025-03-13T13:31:54.551Z"
    }
  ]
}
```

#### Dynamic Phone Number Route

The API provides a dynamic route pattern for working with specific phone numbers:

```
/api/sms/{phone_number}
```

This single route supports both GET and POST methods for retrieving and creating messages.

#### Get Messages for a Specific Phone Number

```
GET /api/sms/9876543210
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

#### Create SMS Message Using General Endpoint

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

#### Create SMS Message for a Specific Phone Number

```
POST /api/sms/9876543210
Content-Type: application/json

{
  "message": "Your message content here",
  "sender": "+1234567890"
}
```

**Required Fields:**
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

## Features

- JSON payload validation
- PostgreSQL database storage with 10-minute expiration
- Automatic deletion of expired messages via scheduled task
- Comprehensive error handling
- RESTful API for sending and retrieving messages
- Cross-Origin Resource Sharing (CORS) support for integration with frontend applications

## Technical Details

- Flask API Port: 5000
- Dynamic Phone Number Route: `/api/sms/{phone_number}`
- POST Request Format: JSON with required fields (message, sender)
- Timestamp Format: ISO 8601 (e.g., "2025-03-13T13:08:54.518817Z")
- Message Expiration: 10 minutes after receipt
- Cleanup Frequency: Every 60 seconds
- CORS Enabled: Yes, for all origins (*)

## Testing

You can test the API using curl commands:

```bash
# Get all active messages
curl http://localhost:5000/api/sms

# Send an SMS using the general endpoint
curl -X POST http://localhost:5000/api/sms \
-H "Content-Type: application/json" \
-d '{
  "phone_number": "9876543210",
  "message": "Test message from general endpoint",
  "sender": "+1234567890"
}'

# Send an SMS to a specific phone number
curl -X POST http://localhost:5000/api/sms/9876543210 \
-H "Content-Type: application/json" \
-d '{
  "message": "Test message from phone-specific endpoint",
  "sender": "+1234567890"
}'

# Get messages for a specific phone number
curl http://localhost:5000/api/sms/9876543210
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