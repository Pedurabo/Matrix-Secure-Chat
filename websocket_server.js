const WebSocket = require('ws');
const http = require('http');

// Create HTTP server
const server = http.createServer((req, res) => {
    res.writeHead(200, { 'Content-Type': 'text/plain' });
    res.end('Matrix Chat WebSocket Server Running\n\nServer Status: Online\nPort: 8081\nConnections: ' + clients.size);
});

// Create WebSocket server
const wss = new WebSocket.Server({ server });

console.log('🔮 Matrix Chat WebSocket Server Starting...');

// Store connected clients
const clients = new Set();

wss.on('connection', (ws, req) => {
    console.log('🔗 New client connected:', req.socket.remoteAddress);
    clients.add(ws);
    
    // Send welcome message
    const welcomeMessage = {
        type: 'system',
        message: 'Welcome to Matrix Chat Server! You are now connected to the Matrix.',
        timestamp: Date.now()
    };
    ws.send(JSON.stringify(welcomeMessage));
    
    // Send connection status
    const statusMessage = {
        type: 'status',
        connected: true,
        clientCount: clients.size,
        timestamp: Date.now()
    };
    ws.send(JSON.stringify(statusMessage));
    
    console.log(`📊 Total clients connected: ${clients.size}`);

    ws.on('message', (data) => {
        try {
            const message = JSON.parse(data.toString());
            console.log('📨 Message received:', message);
            
            // Handle different message types
            switch (message.type) {
                case 'chat':
                    // Echo the message back with AI response
                    const aiResponse = {
                        type: 'chat',
                        message: `AI Agent: I received your message "${message.message}". The Matrix acknowledges your presence.`,
                        timestamp: Date.now()
                    };
                    ws.send(JSON.stringify(aiResponse));
                    
                    // Broadcast to all other clients
                    clients.forEach(client => {
                        if (client !== ws && client.readyState === WebSocket.OPEN) {
                            const broadcastMessage = {
                                type: 'chat',
                                message: `Matrix User: ${message.message}`,
                                timestamp: Date.now()
                            };
                            client.send(JSON.stringify(broadcastMessage));
                        }
                    });
                    break;
                    
                case 'system':
                    if (message.command === 'ping') {
                        const pongMessage = {
                            type: 'pong',
                            timestamp: message.timestamp,
                            responseTime: Date.now() - message.timestamp
                        };
                        ws.send(JSON.stringify(pongMessage));
                    }
                    break;
                    
                default:
                    // Echo unknown message types
                    const echoMessage = {
                        type: 'echo',
                        originalMessage: message,
                        timestamp: Date.now()
                    };
                    ws.send(JSON.stringify(echoMessage));
            }
            
        } catch (error) {
            console.error('❌ Error parsing message:', error);
            const errorMessage = {
                type: 'error',
                message: 'Failed to parse message: ' + error.message,
                timestamp: Date.now()
            };
            ws.send(JSON.stringify(errorMessage));
        }
    });

    ws.on('close', () => {
        console.log('🔌 Client disconnected');
        clients.delete(ws);
        console.log(`📊 Total clients connected: ${clients.size}`);
        
        // Broadcast disconnect to other clients
        const disconnectMessage = {
            type: 'system',
            message: 'A user has disconnected from the Matrix.',
            timestamp: Date.now()
        };
        clients.forEach(client => {
            if (client.readyState === WebSocket.OPEN) {
                client.send(JSON.stringify(disconnectMessage));
            }
        });
    });

    ws.on('error', (error) => {
        console.error('❌ WebSocket error:', error);
        clients.delete(ws);
    });
});

// Handle server errors
server.on('error', (error) => {
    console.error('❌ Server error:', error);
});

// Start server
const PORT = process.env.PORT || 8081;
server.listen(PORT, () => {
    console.log(`🚀 Matrix Chat WebSocket Server running on port ${PORT}`);
    console.log(`🌐 WebSocket URL: ws://localhost:${PORT}`);
    console.log(`📡 HTTP URL: http://localhost:${PORT}`);
    console.log('✅ Server ready to accept connections!');
});

// Graceful shutdown
process.on('SIGINT', () => {
    console.log('\n🛑 Shutting down Matrix Chat WebSocket Server...');
    wss.close(() => {
        server.close(() => {
            console.log('✅ Server shutdown complete');
            process.exit(0);
        });
    });
});

// Keep alive ping (every 30 seconds)
setInterval(() => {
    clients.forEach(client => {
        if (client.readyState === WebSocket.OPEN) {
            const pingMessage = {
                type: 'ping',
                timestamp: Date.now()
            };
            client.send(JSON.stringify(pingMessage));
        }
    });
}, 30000);

console.log('🔮 Matrix Chat WebSocket Server initialized successfully!'); 