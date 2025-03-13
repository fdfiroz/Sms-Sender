const logger = require('../config/logger');

/**
 * Global error handling middleware
 * @param {Error} err - Error object
 * @param {Object} req - Express request object
 * @param {Object} res - Express response object
 * @param {Function} next - Express next function
 */
const errorHandler = (err, req, res, next) => {
  // Log the error
  logger.error('Error:', err.message);
  logger.debug('Error stack:', err.stack);
  
  // Determine HTTP status code based on error type
  // Default to 500 if not specified
  const statusCode = err.statusCode || 500;
  
  // Send a JSON response with error details
  res.status(statusCode).json({
    status: 'error',
    message: err.message || 'Internal Server Error',
    // Include stack trace in development environment only
    ...(process.env.NODE_ENV === 'development' && { stack: err.stack })
  });
};

module.exports = errorHandler;
