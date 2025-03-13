/**
 * Test script to demonstrate automatic deletion of SMS messages after timeout
 * This uses a much shorter timeout (5 seconds) for testing purposes
 */
const express = require('express');
const bodyParser = require('body-parser');
const app = express();
const PORT = 8001;

// Middleware
app.use(bodyParser.json());

// In-memory storage for SMS messages with shorter timeout for testing
const smsStorage = new Map();

// Function to validate phone number (simplified for test)
const isValidPhoneNumber = (phoneNumber) => {
  return phoneNumber && /^\d+$/.test(phoneNumber);
};

// POST endpoint for sending SMS
app.post('/send/:phoneNumber', (req, res) => {
  try {
    const phoneNumber = req.params.phoneNumber;
    
    if (!isValidPhoneNumber(phoneNumber)) {
      return res.status(400).json({
        status: 'error',
        message: 'Invalid phone number format'
      });
    }
    
    if (!req.body || !req.body.message) {
      return res.status(400).json({
        status: 'error',
        message: 'Invalid request body'
      });
    }
    
    // Clear existing timeout if any
    if (smsStorage.has(phoneNumber)) {
      clearTimeout(smsStorage.get(phoneNumber).timeoutId);
      console.log(`Previous message for ${phoneNumber} overwritten`);
    }
    
    // Store with a SHORT timeout of 5 seconds for testing
    const timeoutId = setTimeout(() => {
      if (smsStorage.has(phoneNumber)) {
        smsStorage.delete(phoneNumber);
        console.log(`Message for ${phoneNumber} automatically deleted after 5 seconds`);
      }
    }, 5000); // 5 seconds instead of 10 minutes
    
    // Store the message
    smsStorage.set(phoneNumber, {
      message: req.body,
      timeoutId: timeoutId,
      receivedAt: new Date()
    });
    
    console.log(`SMS stored for ${phoneNumber}: ${JSON.stringify(req.body)}`);
    
    return res.status(200).json({
      status: 'success',
      message: 'SMS stored successfully',
      data: {
        phoneNumber: phoneNumber,
        expiresAt: new Date(Date.now() + 5000) // 5 seconds expiry
      }
    });
  } catch (error) {
    console.error('Error:', error);
    return res.status(500).json({
      status: 'error',
      message: 'Internal server error'
    });
  }
});

// GET endpoint to view all active messages
app.get('/messages', (req, res) => {
  try {
    const messages = Array.from(smsStorage.entries()).map(([phoneNumber, data]) => {
      return {
        phoneNumber,
        message: data.message,
        receivedAt: data.receivedAt,
        expiresAt: new Date(data.receivedAt.getTime() + 5000)
      };
    });
    
    res.status(200).json({
      status: 'success',
      count: messages.length,
      data: messages
    });
  } catch (error) {
    console.error('Error:', error);
    res.status(500).json({
      status: 'error',
      message: 'Internal server error'
    });
  }
});

// Start server
app.listen(PORT, '0.0.0.0', () => {
  console.log(`Test SMS server running on http://0.0.0.0:${PORT}`);
  console.log('This test server uses a 5-second timeout instead of 10 minutes');
  console.log('Send a message and check if it gets deleted automatically after 5 seconds');
});