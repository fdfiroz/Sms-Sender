const validator = require('../utils/validator');
const logger = require('../config/logger');

// In-memory storage for SMS messages
// Using a Map to store messages with phone numbers as keys
const smsStorage = new Map();

/**
 * Forwards SMS message and stores it in memory for 10 minutes
 * @param {Object} req - Express request object
 * @param {Object} res - Express response object
 */
const forwardSMS = (req, res, next) => {
  try {
    // Extract phone number from URL
    const phoneNumber = req.params.phoneNumber;
    
    // Validate phone number
    if (!validator.isValidPhoneNumber(phoneNumber)) {
      return res.status(400).json({
        status: 'error',
        message: 'Invalid phone number format'
      });
    }
    
    // Validate request body
    if (!req.body || Object.keys(req.body).length === 0) {
      return res.status(400).json({
        status: 'error',
        message: 'Request body is empty or invalid'
      });
    }
    
    // Validate SMS message structure
    if (!validator.isValidSMSPayload(req.body)) {
      return res.status(400).json({
        status: 'error',
        message: 'Invalid SMS payload structure'
      });
    }
    
    // Check if there's an existing timeout for this phone number
    if (smsStorage.has(phoneNumber)) {
      // Clear the existing timeout if any
      clearTimeout(smsStorage.get(phoneNumber).timeoutId);
      logger.info(`Previous message for ${phoneNumber} overwritten`);
    }
    
    // Store the message with a timeout for deletion after 10 minutes (600,000 ms)
    const timeoutId = setTimeout(() => {
      if (smsStorage.has(phoneNumber)) {
        smsStorage.delete(phoneNumber);
        logger.info(`Message for ${phoneNumber} automatically deleted after 10 minutes`);
      }
    }, 600000);
    
    // Store the message and timeout ID
    smsStorage.set(phoneNumber, {
      message: req.body,
      timeoutId: timeoutId,
      receivedAt: new Date()
    });
    
    // Log the SMS forwarding
    logger.info(`SMS forwarded to ${phoneNumber}`);
    logger.debug(`SMS content: ${JSON.stringify(req.body)}`);
    
    // In a real application, this is where you would implement the actual
    // forwarding logic to an SMS service provider
    
    // Return success response
    return res.status(200).json({
      status: 'success',
      message: 'SMS forwarded successfully',
      data: {
        phoneNumber: phoneNumber,
        expiresAt: new Date(Date.now() + 600000)
      }
    });
  } catch (error) {
    logger.error('Error in forwardSMS:', error);
    next(error);
  }
};

/**
 * Gets all active SMS messages (for debugging/testing purposes)
 * In a production environment, you might want to remove this or secure it
 */
const getAllActiveSMS = (req, res, next) => {
  try {
    const messages = Array.from(smsStorage.entries()).map(([phoneNumber, data]) => {
      return {
        phoneNumber,
        message: data.message,
        receivedAt: data.receivedAt,
        expiresAt: new Date(data.receivedAt.getTime() + 600000)
      };
    });
    
    res.status(200).json({
      status: 'success',
      count: messages.length,
      data: messages
    });
  } catch (error) {
    logger.error('Error in getAllActiveSMS:', error);
    next(error);
  }
};

// Export the function to be used in routes
module.exports = {
  forwardSMS,
  getAllActiveSMS
};
