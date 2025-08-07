const WebSocket = require('ws');
const { spawn } = require('child_process');
const path = require('path');

describe('Matrix Chat Integration Tests', () => {
    let serverProcess;
    let ws;
    const SERVER_URL = 'ws://localhost:8081';
    const SERVER_PORT = 8081;

    beforeAll(async () => {
        // Start the WebSocket server
        serverProcess = spawn('node', ['websocket_server.js'], {
            stdio: 'pipe',
            cwd: path.join(__dirname, '..')
        });

        // Wait for server to start
        await new Promise(resolve => setTimeout(resolve, 3000));

        // Create WebSocket connection
        ws = new WebSocket(SERVER_URL);
        
        return new Promise((resolve, reject) => {
            ws.on('open', () => {
                console.log('✅ WebSocket connected for testing');
                resolve();
            });
            
            ws.on('error', (error) => {
                console.error('❌ WebSocket connection error:', error);
                reject(error);
            });
        });
    });

    afterAll(async () => {
        // Close WebSocket connection
        if (ws) {
            ws.close();
        }

        // Stop the server
        if (serverProcess) {
            serverProcess.kill('SIGTERM');
            await new Promise(resolve => setTimeout(resolve, 1000));
        }
    });

    test('should connect to WebSocket server', () => {
        expect(ws.readyState).toBe(WebSocket.OPEN);
    });

    test('should receive welcome message on connection', (done) => {
        ws.on('message', (data) => {
            try {
                const message = JSON.parse(data.toString());
                if (message.type === 'system' && message.message.includes('Welcome')) {
                    expect(message.type).toBe('system');
                    expect(message.message).toContain('Welcome');
                    done();
                }
            } catch (error) {
                done(error);
            }
        });
    });

    test('should send and receive chat messages', (done) => {
        const testMessage = {
            type: 'chat',
            message: 'Hello from integration test',
            timestamp: Date.now()
        };

        let messageReceived = false;

        ws.on('message', (data) => {
            try {
                const message = JSON.parse(data.toString());
                if (message.type === 'chat' && message.message.includes('AI:')) {
                    expect(message.type).toBe('chat');
                    expect(message.message).toContain('AI:');
                    expect(message.message).toContain(testMessage.message);
                    messageReceived = true;
                    done();
                }
            } catch (error) {
                if (!messageReceived) {
                    done(error);
                }
            }
        });

        ws.send(JSON.stringify(testMessage));
    });

    test('should handle ping/pong messages', (done) => {
        const pingMessage = {
            type: 'system',
            command: 'ping',
            timestamp: Date.now()
        };

        ws.on('message', (data) => {
            try {
                const message = JSON.parse(data.toString());
                if (message.type === 'pong') {
                    expect(message.type).toBe('pong');
                    expect(message.timestamp).toBe(pingMessage.timestamp);
                    expect(message.responseTime).toBeGreaterThan(0);
                    done();
                }
            } catch (error) {
                done(error);
            }
        });

        ws.send(JSON.stringify(pingMessage));
    });

    test('should handle invalid JSON gracefully', (done) => {
        ws.on('message', (data) => {
            try {
                const message = JSON.parse(data.toString());
                if (message.type === 'error') {
                    expect(message.type).toBe('error');
                    expect(message.message).toContain('Failed to parse message');
                    done();
                }
            } catch (error) {
                done(error);
            }
        });

        ws.send('invalid json message');
    });

    test('should maintain connection stability', async () => {
        const messages = [];
        const messageCount = 10;

        return new Promise((resolve, reject) => {
            let receivedCount = 0;

            ws.on('message', (data) => {
                try {
                    const message = JSON.parse(data.toString());
                    if (message.type === 'chat') {
                        messages.push(message);
                        receivedCount++;
                        
                        if (receivedCount === messageCount) {
                            expect(messages.length).toBe(messageCount);
                            expect(ws.readyState).toBe(WebSocket.OPEN);
                            resolve();
                        }
                    }
                } catch (error) {
                    reject(error);
                }
            });

            // Send multiple messages
            for (let i = 0; i < messageCount; i++) {
                const testMessage = {
                    type: 'chat',
                    message: `Test message ${i + 1}`,
                    timestamp: Date.now()
                };
                ws.send(JSON.stringify(testMessage));
            }
        });
    });
}); 