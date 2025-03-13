# SMS Forwarding API

A lightweight REST API for SMS message handling built with Flask and PostgreSQL. The service stores any JSON-formatted message for 10 minutes and automatically deletes it afterward.

## System Architecture

The system consists of two main components:

1. **Flask REST API** - Provides endpoints for sending and retrieving messages in any JSON format.

2. **Automatic Cleanup Scheduler** - Background process that removes expired messages every 60 seconds.

## API Endpoints

### Message Endpoints

#### General Endpoint

The API provides a general endpoint for working with all messages:

```
/api/sms
```

This endpoint supports both GET and POST methods:
- GET: Retrieve only unread messages by default
- POST: Create a new message with any JSON structure

##### Get Unread Messages (Default Behavior)

```
GET /api/sms
```

This will only return unread messages and automatically mark them as read after retrieval.

##### Get All Messages (Including Read Messages)

```
GET /api/sms?include_read=true
```

Use the `include_read=true` parameter to retrieve all messages, including ones that have been previously read.

**Success Response:**
```json
{
  "status": "success",
  "count": 2,
  "data": [
    {
      "id": 10,
      "phoneNumber": "8005551212",
      "message": {
        "notification_type": "alert",
        "priority": "high",
        "user_details": {
          "name": "John Doe",
          "email": "john@example.com",
          "preferences": {
            "channel": "sms",
            "frequency": "immediate"
          }
        },
        "locations": [
          {"id": 1, "name": "Office"},
          {"id": 2, "name": "Home"}
        ]
      },
      "sender": "system",
      "timestamp": "2025-03-13T14:05:53.150978Z",
      "receivedAt": "2025-03-13T14:05:53.150992Z",
      "expiresAt": "2025-03-13T14:15:53.150992Z",
      "read": false
    },
    {
      "id": 9,
      "phoneNumber": "default",
      "message": {
        "customer_id": 12345,
        "delivery_date": "2025-03-20",
        "price": 499.99,
        "product": "Smart TV",
        "status": "shipped"
      },
      "sender": "system",
      "timestamp": "2025-03-13T14:05:47.524826Z",
      "receivedAt": "2025-03-13T14:05:47.524834Z",
      "expiresAt": "2025-03-13T14:15:47.524834Z",
      "read": false
    }
  ]
}
```

#### Dynamic Phone Number Route

The API provides a dynamic route pattern for working with specific phone numbers:

```
/api/sms/{phone_number}
```

This route supports both GET and POST methods for retrieving and creating messages for specific phone numbers.

#### Get Messages for a Specific Phone Number

By default, only unread messages will be returned:

```
GET /api/sms/8005551212
```

To include previously read messages:

```
GET /api/sms/8005551212?include_read=true
```

**Success Response:**
```json
{
  "status": "success",
  "count": 1,
  "data": [
    {
      "id": 10,
      "phoneNumber": "8005551212",
      "message": {
        "notification_type": "alert",
        "priority": "high",
        "user_details": {
          "name": "John Doe",
          "email": "john@example.com",
          "preferences": {
            "channel": "sms",
            "frequency": "immediate"
          }
        },
        "locations": [
          {"id": 1, "name": "Office"},
          {"id": 2, "name": "Home"}
        ]
      },
      "sender": "system",
      "timestamp": "2025-03-13T14:05:53.150978Z",
      "receivedAt": "2025-03-13T14:05:53.150992Z",
      "expiresAt": "2025-03-13T14:15:53.150992Z",
      "read": false
    }
  ]
}
```

#### Create Message Using General Endpoint

```
POST /api/sms
Content-Type: application/json

{
  "customer_id": 12345,
  "product": "Smart TV",
  "price": 499.99,
  "status": "shipped",
  "delivery_date": "2025-03-20"
}
```

**JSON Structure:**
- Any valid JSON object is accepted
- If "phone_number" is included, it will be used as the recipient number, otherwise "default" is used
- If "sender" is included, it will be used as the sender, otherwise "system" is used

#### Create Message for a Specific Phone Number

```
POST /api/sms/8005551212
Content-Type: application/json

{
  "notification_type": "alert",
  "priority": "high",
  "user_details": {
    "name": "John Doe",
    "email": "john@example.com",
    "preferences": {
      "channel": "sms",
      "frequency": "immediate"
    }
  },
  "locations": [
    {"id": 1, "name": "Office"},
    {"id": 2, "name": "Home"}
  ]
}
```

**JSON Structure:**
- Any valid JSON object is accepted
- The phone number from the URL is always used, ignoring any "phone_number" in the JSON payload
- If "sender" is included, it will be used as the sender, otherwise "system" is used

**Success Response:**
```json
{
  "status": "success",
  "message": "SMS stored successfully",
  "data": {
    "id": 10,
    "phoneNumber": "8005551212",
    "receivedAt": "2025-03-13T14:05:53.150992Z",
    "expiresAt": "2025-03-13T14:15:53.150992Z"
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

- Flexible JSON payload acceptance - no specific format requirements
- Only returns unread messages by default (GET requests mark messages as read)
- Optional parameter to include previously read messages
- PostgreSQL database storage with 10-minute expiration
- Automatic deletion of expired messages via scheduled task
- Comprehensive error handling
- RESTful API for sending and retrieving messages
- Cross-Origin Resource Sharing (CORS) support for integration with frontend applications

## Technical Details

- Flask API Port: 5000
- Dynamic Phone Number Route: `/api/sms/{phone_number}`
- POST Request Format: Any valid JSON object
- Timestamp Format: ISO 8601 (e.g., "2025-03-13T13:08:54.518817Z")
- Message Expiration: 10 minutes after receipt
- Cleanup Frequency: Every 60 seconds
- Read Status: Messages are marked as read after retrieval
- CORS Enabled: Yes, for all origins (*)

## Testing

You can test the API using curl commands:

```bash
# Get only unread messages (default behavior)
curl http://localhost:5000/api/sms

# Get all messages including previously read ones
curl "http://localhost:5000/api/sms?include_read=true"

# Send a message with arbitrary JSON structure using the general endpoint
curl -X POST http://localhost:5000/api/sms \
-H "Content-Type: application/json" \
-d '{
  "customer_id": 12345,
  "product": "Smart TV",
  "price": 499.99,
  "status": "shipped",
  "delivery_date": "2025-03-20"
}'

# Send a message with arbitrary JSON structure to a specific phone number
curl -X POST http://localhost:5000/api/sms/8005551212 \
-H "Content-Type: application/json" \
-d '{
  "notification_type": "alert",
  "priority": "high",
  "user_details": {
    "name": "John Doe",
    "email": "john@example.com",
    "preferences": {
      "channel": "sms",
      "frequency": "immediate"
    }
  },
  "locations": [
    {"id": 1, "name": "Office"},
    {"id": 2, "name": "Home"}
  ]
}'

# Get only unread messages for a specific phone number
curl http://localhost:5000/api/sms/8005551212

# Get all messages for a specific phone number, including read ones
curl "http://localhost:5000/api/sms/8005551212?include_read=true"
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
- 400: Bad request (missing or invalid JSON)
- 404: Resource not found
- 500: Server error