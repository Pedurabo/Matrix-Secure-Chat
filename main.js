const { app, BrowserWindow, ipcMain, Menu, dialog } = require('electron');
const path = require('path');
const WebSocket = require('ws');

let mainWindow;
let websocket = null;
let isConnected = false;

function createWindow() {
    // Create the browser window
    mainWindow = new BrowserWindow({
        width: 1200,
        height: 800,
        minWidth: 800,
        minHeight: 600,
        webPreferences: {
            nodeIntegration: true,
            contextIsolation: false,
            enableRemoteModule: true,
            webSecurity: false
        },
        icon: path.join(__dirname, 'public', 'icon.png'),
        titleBarStyle: 'default',
        show: false,
        backgroundColor: '#000000'
    });

    // Load the HTML file
    mainWindow.loadFile(path.join(__dirname, 'public', 'matrix_chat_csp_fixed.html'));

    // Show window when ready
    mainWindow.once('ready-to-show', () => {
        mainWindow.show();
        console.log('🔮 Matrix Chat Desktop App Started');
    });

    // Handle window closed
    mainWindow.on('closed', () => {
        mainWindow = null;
        if (websocket) {
            websocket.close();
            websocket = null;
        }
    });

    // Create application menu
    createMenu();
}

function createMenu() {
    const template = [
        {
            label: 'File',
            submenu: [
                {
                    label: 'Connect',
                    accelerator: 'CmdOrCtrl+Shift+C',
                    click: () => {
                        mainWindow.webContents.send('menu-connect');
                    }
                },
                {
                    label: 'Disconnect',
                    accelerator: 'CmdOrCtrl+Shift+D',
                    click: () => {
                        mainWindow.webContents.send('menu-disconnect');
                    }
                },
                { type: 'separator' },
                {
                    label: 'Clear Messages',
                    accelerator: 'CmdOrCtrl+L',
                    click: () => {
                        mainWindow.webContents.send('menu-clear');
                    }
                },
                { type: 'separator' },
                {
                    label: 'Exit',
                    accelerator: process.platform === 'darwin' ? 'Cmd+Q' : 'Ctrl+Q',
                    click: () => {
                        app.quit();
                    }
                }
            ]
        },
        {
            label: 'Edit',
            submenu: [
                { role: 'undo' },
                { role: 'redo' },
                { type: 'separator' },
                { role: 'cut' },
                { role: 'copy' },
                { role: 'paste' },
                { role: 'selectall' }
            ]
        },
        {
            label: 'View',
            submenu: [
                { role: 'reload' },
                { role: 'forceReload' },
                { role: 'toggleDevTools' },
                { type: 'separator' },
                { role: 'resetZoom' },
                { role: 'zoomIn' },
                { role: 'zoomOut' },
                { type: 'separator' },
                { role: 'togglefullscreen' }
            ]
        },
        {
            label: 'Window',
            submenu: [
                { role: 'minimize' },
                { role: 'close' }
            ]
        },
        {
            label: 'Help',
            submenu: [
                {
                    label: 'About Matrix Chat',
                    click: () => {
                        dialog.showMessageBox(mainWindow, {
                            type: 'info',
                            title: 'About Matrix Chat',
                            message: 'Matrix Chat Desktop Application',
                            detail: 'A secure, real-time chat application with Matrix-style interface.\n\nVersion: 1.0.0\nBuilt with Electron'
                        });
                    }
                }
            ]
        }
    ];

    const menu = Menu.buildFromTemplate(template);
    Menu.setApplicationMenu(menu);
}

// Enhanced connection manager
let connectionAttempts = 0;
let maxReconnectAttempts = 10;
let reconnectInterval = null;
let heartbeatInterval = null;

function connectWebSocket(url) {
    return new Promise((resolve, reject) => {
        try {
            connectionAttempts++;
            console.log(`🔗 Connection attempt ${connectionAttempts} to ${url}`);

            if (websocket) {
                console.log('🔌 Closing existing WebSocket connection');
                websocket.removeAllListeners();
                websocket.close();
                websocket = null;
            }

            websocket = new WebSocket(url, {
                handshakeTimeout: 30000,
                perMessageDeflate: false,
                skipUTF8Validation: true
            });

            // Set connection timeout
            const connectionTimeout = setTimeout(() => {
                if (websocket && websocket.readyState === WebSocket.CONNECTING) {
                    console.log('⏰ WebSocket connection timeout');
                    websocket.close();
                    reject(new Error('Connection timeout'));
                }
            }, 15000); // 15 second timeout

            websocket.on('open', () => {
                console.log('✅ WebSocket connected from main process');
                clearTimeout(connectionTimeout);
                connectionAttempts = 0; // Reset on successful connection
                isConnected = true;
                
                // Start heartbeat
                startHeartbeat();
                
                mainWindow.webContents.send('websocket-status', { 
                    connected: true,
                    connectionAttempts: connectionAttempts
                });
                
                resolve({ success: true });
            });

            websocket.on('message', (data) => {
                try {
                    const message = JSON.parse(data.toString());
                    console.log('📨 WebSocket message received:', message);
                    
                    // Handle different message types
                    if (message.type === 'ping') {
                        // Respond to server ping
                        const pongMessage = {
                            type: 'pong',
                            timestamp: message.timestamp
                        };
                        websocket.send(JSON.stringify(pongMessage));
                    }
                    
                    mainWindow.webContents.send('websocket-message', message);
                } catch (error) {
                    console.error('❌ Failed to parse WebSocket message:', error);
                }
            });

            websocket.on('close', (code, reason) => {
                console.log(`🔌 WebSocket disconnected. Code: ${code}, Reason: ${reason.toString()}`);
                clearTimeout(connectionTimeout);
                stopHeartbeat();
                isConnected = false;
                
                mainWindow.webContents.send('websocket-status', { 
                    connected: false,
                    code: code,
                    reason: reason.toString()
                });

                // Auto-reconnect logic
                if (connectionAttempts < maxReconnectAttempts && !reconnectInterval) {
                    const delay = Math.min(1000 * Math.pow(2, connectionAttempts), 30000); // Exponential backoff, max 30s
                    console.log(`🔄 Attempting to reconnect in ${delay/1000}s (attempt ${connectionAttempts + 1}/${maxReconnectAttempts})`);
                    
                    reconnectInterval = setTimeout(() => {
                        reconnectInterval = null;
                        connectWebSocket(url).catch(console.error);
                    }, delay);
                } else if (connectionAttempts >= maxReconnectAttempts) {
                    console.log('❌ Max reconnection attempts reached');
                    mainWindow.webContents.send('websocket-error', { 
                        error: 'Max reconnection attempts reached'
                    });
                }
            });

            websocket.on('error', (error) => {
                console.error(`❌ WebSocket error:`, error);
                clearTimeout(connectionTimeout);
                stopHeartbeat();
                
                mainWindow.webContents.send('websocket-error', { 
                    error: error.message,
                    connectionAttempts: connectionAttempts
                });
                
                if (websocket.readyState !== WebSocket.OPEN) {
                    reject(error);
                }
            });

            websocket.on('ping', () => {
                console.log('🏓 Received ping from server');
                websocket.pong();
            });

        } catch (error) {
            console.error('❌ Failed to create WebSocket:', error);
            reject(error);
        }
    });
}

function startHeartbeat() {
    stopHeartbeat(); // Clear existing heartbeat
    
    heartbeatInterval = setInterval(() => {
        if (websocket && websocket.readyState === WebSocket.OPEN) {
            try {
                websocket.ping();
                console.log('💓 Sent ping to server');
            } catch (error) {
                console.error('❌ Failed to send ping:', error);
            }
        }
    }, 25000); // 25 seconds
}

function stopHeartbeat() {
    if (heartbeatInterval) {
        clearInterval(heartbeatInterval);
        heartbeatInterval = null;
    }
}

// IPC handlers for renderer process communication
ipcMain.handle('connect-websocket', async (event, url = 'ws://localhost:8081') => {
    try {
        return await connectWebSocket(url);
    } catch (error) {
        console.error('❌ Failed to connect WebSocket:', error);
        return { success: false, error: error.message };
    }
});

ipcMain.handle('disconnect-websocket', async () => {
    try {
        if (websocket) {
            websocket.close();
            websocket = null;
        }
        isConnected = false;
        return { success: true };
    } catch (error) {
        console.error('Failed to disconnect WebSocket:', error);
        return { success: false, error: error.message };
    }
});

ipcMain.handle('send-websocket-message', async (event, message) => {
    try {
        if (websocket && isConnected) {
            websocket.send(JSON.stringify(message));
            return { success: true };
        } else {
            return { success: false, error: 'Not connected' };
        }
    } catch (error) {
        console.error('Failed to send WebSocket message:', error);
        return { success: false, error: error.message };
    }
});

ipcMain.handle('get-connection-status', async () => {
    return { connected: isConnected };
});

// App event handlers
app.whenReady().then(createWindow);

app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') {
        app.quit();
    }
});

app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
        createWindow();
    }
});

// Handle app quit
app.on('before-quit', () => {
    if (websocket) {
        websocket.close();
    }
});

console.log('🔮 Matrix Chat Desktop App - Main Process Started'); 