const WebSocket = require('ws');
const http = require('http');

// Store connected clients (must be declared before server creation)
const clients = new Set();

// Create HTTP server
const server = http.createServer((req, res) => {
    res.writeHead(200, { 
        'Content-Type': 'text/plain',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type'
    });
    res.end(`Matrix Chat WebSocket Server Running

Server Status: Online
Port: 8081
Connections: ${clients.size}
Uptime: ${Math.floor(process.uptime())} seconds
Memory Usage: ${Math.round(process.memoryUsage().heapUsed / 1024 / 1024)} MB`);
});

// Create WebSocket server with enhanced configuration
const wss = new WebSocket.Server({ 
    server,
    perMessageDeflate: {
        zlibDeflateOptions: {
            chunkSize: 1024,
            windowBits: 13,
            concurrencyLimit: 10,
        },
        threshold: 1024,
        concurrencyLimit: 10,
        serverMaxWindowBits: 13,
        clientMaxWindowBits: 13,
        serverMaxNoContextTakeover: false,
        clientMaxNoContextTakeover: false,
    },
    maxPayload: 100 * 1024 * 1024, // 100MB
});

console.log('🔮 Matrix Chat WebSocket Server Starting...');

wss.on('connection', (ws, req) => {
    const clientId = Math.random().toString(36).substring(7);
    const clientIP = req.socket.remoteAddress || 'unknown';
    
    console.log(`🔗 New client connected: ${clientIP} (ID: ${clientId})`);
    
    // Enhanced client object with metadata
    const clientData = {
        ws,
        id: clientId,
        ip: clientIP,
        connectedAt: Date.now(),
        lastPing: Date.now(),
        messageCount: 0
    };
    
    clients.add(clientData);
    
    // Configure WebSocket settings
    ws.isAlive = true;
    ws.clientId = clientId;
    
    // Send welcome message with delay to ensure connection stability
    setTimeout(() => {
        try {
            const welcomeMessage = {
                type: 'system',
                message: `Welcome to Matrix Chat Server! You are now connected to the Matrix. Your ID: ${clientId}`,
                timestamp: Date.now(),
                clientId: clientId
            };
            
            if (ws.readyState === WebSocket.OPEN) {
                ws.send(JSON.stringify(welcomeMessage));
                console.log(`✅ Welcome message sent to client ${clientId}`);
            }
        } catch (error) {
            console.error(`❌ Failed to send welcome message to ${clientId}:`, error);
        }
    }, 100);
    
    // Send connection status
    setTimeout(() => {
        try {
            const statusMessage = {
                type: 'status',
                connected: true,
                clientCount: clients.size,
                clientId: clientId,
                timestamp: Date.now()
            };
            
            if (ws.readyState === WebSocket.OPEN) {
                ws.send(JSON.stringify(statusMessage));
                console.log(`📊 Total clients connected: ${clients.size}`);
            }
        } catch (error) {
            console.error(`❌ Failed to send status message to ${clientId}:`, error);
        }
    }, 200);

    // Handle incoming messages
    ws.on('message', (data) => {
        try {
            const message = JSON.parse(data.toString());
            console.log(`📨 Message received from ${clientId}:`, message);
            
            // Update client activity
            const client = Array.from(clients).find(c => c.id === clientId);
            if (client) {
                client.lastPing = Date.now();
                client.messageCount++;
            }
            
            // Handle different message types
            switch (message.type) {
                case 'chat':
                    try {
                        // Echo the message back with AI response
                        const aiResponse = {
                            type: 'chat',
                            message: `AI Agent: I received your message "${message.message}". The Matrix acknowledges your presence.`,
                            timestamp: Date.now(),
                            clientId: clientId
                        };
                        
                        if (ws.readyState === WebSocket.OPEN) {
                            ws.send(JSON.stringify(aiResponse));
                        }
                        
                        // Broadcast to all other clients
                        clients.forEach(client => {
                            if (client.id !== clientId && client.ws.readyState === WebSocket.OPEN) {
                                try {
                                    const broadcastMessage = {
                                        type: 'chat',
                                        message: `Matrix User ${clientId}: ${message.message}`,
                                        timestamp: Date.now(),
                                        fromClient: clientId
                                    };
                                    client.ws.send(JSON.stringify(broadcastMessage));
                                } catch (broadcastError) {
                                    console.error(`❌ Failed to broadcast to client ${client.id}:`, broadcastError);
                                }
                            }
                        });
                    } catch (chatError) {
                        console.error(`❌ Error handling chat message from ${clientId}:`, chatError);
                    }
                    break;
                    
                case 'system':
                    if (message.command === 'ping') {
                        try {
                            ws.isAlive = true;
                            const pongMessage = {
                                type: 'pong',
                                timestamp: message.timestamp,
                                responseTime: Date.now() - message.timestamp,
                                clientId: clientId
                            };
                            
                            if (ws.readyState === WebSocket.OPEN) {
                                ws.send(JSON.stringify(pongMessage));
                            }
                        } catch (pingError) {
                            console.error(`❌ Error handling ping from ${clientId}:`, pingError);
                        }
                    }
                    break;
                    
                default:
                    try {
                        // Echo unknown message types
                        const echoMessage = {
                            type: 'echo',
                            originalMessage: message,
                            timestamp: Date.now(),
                            clientId: clientId
                        };
                        
                        if (ws.readyState === WebSocket.OPEN) {
                            ws.send(JSON.stringify(echoMessage));
                        }
                    } catch (echoError) {
                        console.error(`❌ Error echoing message from ${clientId}:`, echoError);
                    }
            }
            
        } catch (error) {
            console.error(`❌ Error parsing message from ${clientId}:`, error);
            try {
                const errorMessage = {
                    type: 'error',
                    message: 'Failed to parse message: ' + error.message,
                    timestamp: Date.now(),
                    clientId: clientId
                };
                
                if (ws.readyState === WebSocket.OPEN) {
                    ws.send(JSON.stringify(errorMessage));
                }
            } catch (sendError) {
                console.error(`❌ Failed to send error message to ${clientId}:`, sendError);
            }
        }
    });

    // Handle pong messages (heartbeat response)
    ws.on('pong', () => {
        ws.isAlive = true;
        console.log(`💓 Pong received from client ${clientId}`);
    });

    ws.on('close', (code, reason) => {
        console.log(`🔌 Client ${clientId} disconnected. Code: ${code}, Reason: ${reason}`);
        
        // Remove client from clients set
        const clientToRemove = Array.from(clients).find(c => c.id === clientId);
        if (clientToRemove) {
            clients.delete(clientToRemove);
            console.log(`📊 Total clients connected: ${clients.size}`);
            
            // Broadcast disconnect to other clients
            const disconnectMessage = {
                type: 'system',
                message: `Matrix user ${clientId} has disconnected from the Matrix.`,
                timestamp: Date.now(),
                disconnectedClient: clientId
            };
            
            clients.forEach(client => {
                try {
                    if (client.ws.readyState === WebSocket.OPEN) {
                        client.ws.send(JSON.stringify(disconnectMessage));
                    }
                } catch (broadcastError) {
                    console.error(`❌ Failed to broadcast disconnect to client ${client.id}:`, broadcastError);
                }
            });
        }
    });

    ws.on('error', (error) => {
        console.error(`❌ WebSocket error for client ${clientId}:`, error);
        
        // Remove client from clients set
        const clientToRemove = Array.from(clients).find(c => c.id === clientId);
        if (clientToRemove) {
            clients.delete(clientToRemove);
        }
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
function gracefulShutdown(signal) {
    console.log(`\n🛑 Received ${signal}. Shutting down Matrix Chat WebSocket Server...`);
    
    // Clear intervals
    clearInterval(heartbeatInterval);
    clearInterval(healthMonitorInterval);
    
    // Close all client connections
    clients.forEach(client => {
        try {
            if (client.ws.readyState === WebSocket.OPEN) {
                const shutdownMessage = {
                    type: 'system',
                    message: 'Server is shutting down. Please reconnect in a moment.',
                    timestamp: Date.now()
                };
                client.ws.send(JSON.stringify(shutdownMessage));
                client.ws.close(1001, 'Server shutdown');
            }
        } catch (error) {
            console.error(`❌ Error closing client ${client.id}:`, error);
        }
    });
    
    // Close WebSocket server
    wss.close(() => {
        console.log('🔌 WebSocket server closed');
        
        // Close HTTP server
        server.close(() => {
            console.log('🌐 HTTP server closed');
            console.log('✅ Server shutdown complete');
            process.exit(0);
        });
    });
    
    // Force shutdown after 30 seconds
    setTimeout(() => {
        console.log('⚠️ Force shutdown after timeout');
        process.exit(1);
    }, 30000);
}

process.on('SIGINT', () => gracefulShutdown('SIGINT'));
process.on('SIGTERM', () => gracefulShutdown('SIGTERM'));

// Enhanced heartbeat mechanism (every 15 seconds)
const heartbeatInterval = setInterval(() => {
    console.log('💓 Running heartbeat check...');
    
    const deadClients = [];
    
    clients.forEach(client => {
        try {
            if (client.ws.readyState === WebSocket.OPEN) {
                if (client.ws.isAlive === false) {
                    console.log(`💀 Client ${client.id} failed heartbeat, terminating`);
                    client.ws.terminate();
                    deadClients.push(client);
                    return;
                }
                
                // Mark as potentially dead, will be cleared on pong
                client.ws.isAlive = false;
                
                // Send ping
                client.ws.ping((error) => {
                    if (error) {
                        console.error(`❌ Ping error for client ${client.id}:`, error);
                        deadClients.push(client);
                    }
                });
                
                // Also send JSON ping message for application-level heartbeat
                const pingMessage = {
                    type: 'ping',
                    timestamp: Date.now(),
                    serverUptime: Math.floor(process.uptime())
                };
                
                client.ws.send(JSON.stringify(pingMessage));
                
            } else {
                console.log(`🔌 Client ${client.id} connection not open, removing`);
                deadClients.push(client);
            }
        } catch (error) {
            console.error(`❌ Heartbeat error for client ${client.id}:`, error);
            deadClients.push(client);
        }
    });
    
    // Clean up dead clients
    deadClients.forEach(client => {
        clients.delete(client);
    });
    
    if (deadClients.length > 0) {
        console.log(`🧹 Cleaned up ${deadClients.length} dead clients. Active clients: ${clients.size}`);
    }
    
}, 15000);

// Health monitoring (every 5 minutes)
const healthMonitorInterval = setInterval(() => {
    const uptime = Math.floor(process.uptime());
    const memUsage = process.memoryUsage();
    
    console.log(`🏥 Health Check - Uptime: ${uptime}s, Memory: ${Math.round(memUsage.heapUsed / 1024 / 1024)}MB, Clients: ${clients.size}`);
    
    // Send health status to all clients
    const healthMessage = {
        type: 'health',
        serverUptime: uptime,
        memoryUsage: Math.round(memUsage.heapUsed / 1024 / 1024),
        activeClients: clients.size,
        timestamp: Date.now()
    };
    
    clients.forEach(client => {
        try {
            if (client.ws.readyState === WebSocket.OPEN) {
                client.ws.send(JSON.stringify(healthMessage));
            }
        } catch (error) {
            console.error(`❌ Failed to send health message to client ${client.id}:`, error);
        }
    });
    
}, 300000);

console.log('🔮 Matrix Chat WebSocket Server initialized successfully!'); 