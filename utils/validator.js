/**
 * Validates phone number format
 * This is a basic validation and can be extended for specific requirements
 * @param {string} phoneNumber - The phone number to validate
 * @returns {boolean} - True if valid, false otherwise
 */
const isValidPhoneNumber = (phoneNumber) => {
  // Basic validation to ensure it's not empty and contains only digits
  // This can be enhanced with more specific validation rules if needed
  return phoneNumber && /^\d+$/.test(phoneNumber);
};

/**
 * Validates SMS payload structure
 * @param {Object} payload - The SMS message payload
 * @returns {boolean} - True if valid, false otherwise
 */
const isValidSMSPayload = (payload) => {
  // Check if payload is an object
  if (!payload || typeof payload !== 'object') {
    return false;
  }
  
  // Check if required fields exist based on the sample request
  if (!payload.message || typeof payload.message !== 'string') {
    return false;
  }
  
  // Require sender field
  if (!payload.sender || typeof payload.sender !== 'string') {
    return false;
  }
  
  // Require and validate timestamp field
  if (!payload.timestamp || typeof payload.timestamp !== 'string') {
    return false;
  }
  
  // Validate timestamp format (ISO 8601)
  const timestampRegex = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?([+-]\d{2}:\d{2}|Z)$/;
  if (!timestampRegex.test(payload.timestamp)) {
    return false;
  }
  
  return true;
};

module.exports = {
  isValidPhoneNumber,
  isValidSMSPayload
};
