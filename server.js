const express = require('express');
const bodyParser = require('body-parser');
const smsController = require('./controllers/smsController');
const errorHandler = require('./middleware/errorHandler');
const logger = require('./config/logger');

// Initialize Express app
const app = express();
const PORT = process.env.PORT || 8000;

// Middleware
app.use(bodyParser.json());

// Routes
app.post('/send/:phoneNumber', smsController.forwardSMS);

// Get all active SMS messages (for debugging/testing purposes)
app.get('/messages', smsController.getAllActiveSMS);

// Health check route
app.get('/health', (req, res) => {
  res.status(200).json({ status: 'ok', message: 'Server is running' });
});

// 404 handler for undefined routes
app.use((req, res) => {
  res.status(404).json({ 
    status: 'error', 
    message: 'Route not found' 
  });
});

// Error handling middleware
app.use(errorHandler);

// Start server
app.listen(PORT, '0.0.0.0', () => {
  logger.info(`SMS Forwarding Server running on http://0.0.0.0:${PORT}`);
});

// Handle unexpected errors and ensure graceful shutdown
process.on('uncaughtException', (error) => {
  logger.error('Uncaught Exception:', error);
  process.exit(1);
});

process.on('unhandledRejection', (reason, promise) => {
  logger.error('Unhandled Rejection at:', promise, 'reason:', reason);
  process.exit(1);
});

module.exports = app;
