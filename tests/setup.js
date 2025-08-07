// Global test setup
console.log('🧪 Setting up Matrix Chat test environment...');

// Increase timeout for WebSocket tests
jest.setTimeout(30000);

// Global test utilities
global.testUtils = {
  // Wait for a condition to be true
  waitFor: (condition, timeout = 5000) => {
    return new Promise((resolve, reject) => {
      const startTime = Date.now();
      
      const check = () => {
        if (condition()) {
          resolve();
        } else if (Date.now() - startTime > timeout) {
          reject(new Error('Timeout waiting for condition'));
        } else {
          setTimeout(check, 100);
        }
      };
      
      check();
    });
  },

  // Create a test WebSocket message
  createTestMessage: (type, message, timestamp = Date.now()) => ({
    type,
    message,
    timestamp
  }),

  // Mock console methods to avoid noise in tests
  mockConsole: () => {
    const originalLog = console.log;
    const originalError = console.error;
    const originalWarn = console.warn;

    console.log = jest.fn();
    console.error = jest.fn();
    console.warn = jest.fn();

    return {
      restore: () => {
        console.log = originalLog;
        console.error = originalError;
        console.warn = originalWarn;
      }
    };
  }
};

// Global test matchers
expect.extend({
  toBeWebSocketMessage(received, expectedType) {
    const pass = received && 
                 typeof received === 'object' && 
                 received.type === expectedType &&
                 typeof received.timestamp === 'number';
    
    return {
      pass,
      message: () => 
        `expected ${received} to be a WebSocket message of type ${expectedType}`
    };
  }
});

console.log('✅ Matrix Chat test environment ready!'); 