#!/usr/bin/env python3
"""
Quick Fix Script for Matrix Chat UI/UX Issues
"""

import os
import sys
import subprocess
import time
import requests
import json

def check_server_status():
    """Check if servers are running"""
    print("🔍 Checking server status...")
    
    # Check HTTP server
    try:
        response = requests.get('http://localhost:3000', timeout=5)
        print("✅ HTTP server is running on port 3000")
    except:
        print("❌ HTTP server not running on port 3000")
        return False
    
    # Check WebSocket server
    try:
        response = requests.get('http://localhost:8081', timeout=5)
        print("✅ WebSocket server is running on port 8081")
    except:
        print("❌ WebSocket server not running on port 8081")
        return False
    
    return True

def start_servers():
    """Start the required servers"""
    print("🚀 Starting servers...")
    
    # Start HTTP server
    try:
        subprocess.Popen(['python', '-m', 'http.server', '3000'], 
                        cwd='public', 
                        stdout=subprocess.DEVNULL, 
                        stderr=subprocess.DEVNULL)
        print("✅ HTTP server started")
        time.sleep(2)
    except Exception as e:
        print(f"❌ Failed to start HTTP server: {e}")
        return False
    
    # Start WebSocket server
    try:
        subprocess.Popen(['python', 'scripts/websocket_server_final.py'], 
                        stdout=subprocess.DEVNULL, 
                        stderr=subprocess.DEVNULL)
        print("✅ WebSocket server started")
        time.sleep(2)
    except Exception as e:
        print(f"❌ Failed to start WebSocket server: {e}")
        return False
    
    return True

def create_fixed_html():
    """Create a fixed version of the HTML file"""
    print("🔧 Creating fixed HTML file...")
    
    fixed_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Matrix Secure Chat - Fixed</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: monospace; 
            background: #000; 
            color: #00ff41; 
            height: 100vh; 
            display: flex; 
            flex-direction: column; 
        }
        .header { 
            background: #001a00; 
            padding: 15px; 
            border-bottom: 2px solid #00ff41; 
            display: flex; 
            justify-content: space-between; 
            align-items: center; 
        }
        .btn { 
            background: transparent; 
            border: 2px solid #00ff41; 
            color: #00ff41; 
            padding: 8px 16px; 
            cursor: pointer; 
            margin: 0 5px; 
        }
        .btn:hover { background: #00ff41; color: #000; }
        .btn:disabled { opacity: 0.5; cursor: not-allowed; }
        .chat-main { 
            flex: 1; 
            display: flex; 
            flex-direction: column; 
            padding: 20px; 
        }
        .messages { 
            flex: 1; 
            background: rgba(0,20,0,0.3); 
            border: 1px solid #00ff41; 
            padding: 15px; 
            overflow-y: auto; 
            margin-bottom: 20px; 
        }
        .message { 
            padding: 10px; 
            margin: 5px 0; 
            border-left: 3px solid #00ff41; 
            background: rgba(0,255,65,0.1); 
        }
        .message.user { border-left-color: #0066ff; align-self: flex-end; }
        .message.ai { border-left-color: #00ff41; }
        .message.system { border-left-color: #ff6600; font-style: italic; }
        .input-container { 
            display: flex; 
            gap: 10px; 
        }
        .message-input { 
            flex: 1; 
            background: rgba(0,20,0,0.5); 
            border: 2px solid #00ff41; 
            color: #00ff41; 
            padding: 12px; 
            font-family: monospace; 
        }
        .send-btn { 
            background: #00ff41; 
            color: #000; 
            border: none; 
            padding: 12px 20px; 
            cursor: pointer; 
            font-weight: bold; 
        }
        .status { display: flex; align-items: center; gap: 10px; }
        .status-dot { 
            width: 12px; 
            height: 12px; 
            border-radius: 50%; 
            background: #ff0000; 
        }
        .status-dot.connected { background: #00ff41; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🔮 Matrix Secure Chat</h1>
        <div class="status">
            <div class="status-dot" id="statusDot"></div>
            <span id="statusText">Disconnected</span>
        </div>
        <div>
            <button class="btn" id="connectBtn">Connect</button>
            <button class="btn" id="disconnectBtn">Disconnect</button>
            <button class="btn" id="clearBtn">Clear</button>
        </div>
    </div>
    
    <div class="chat-main">
        <div class="messages" id="messages">
            <div class="message system">🔮 Matrix Secure Chat initialized</div>
            <div class="message system">📊 Click Connect to establish connection</div>
        </div>
        <div class="input-container">
            <textarea class="message-input" id="messageInput" placeholder="Enter your message..." rows="2"></textarea>
            <button class="send-btn" id="sendBtn">Send</button>
        </div>
    </div>

    <script>
        // Global variables
        let websocket = null;
        let isConnected = false;
        
        // DOM elements
        const connectBtn = document.getElementById('connectBtn');
        const disconnectBtn = document.getElementById('disconnectBtn');
        const clearBtn = document.getElementById('clearBtn');
        const sendBtn = document.getElementById('sendBtn');
        const messageInput = document.getElementById('messageInput');
        const messages = document.getElementById('messages');
        const statusDot = document.getElementById('statusDot');
        const statusText = document.getElementById('statusText');
        
        // Logging function
        function log(message, type = 'info') {
            console.log(`[${new Date().toISOString()}] [${type.toUpperCase()}] ${message}`);
        }
        
        // Update status
        function updateStatus(text, type) {
            statusText.textContent = text;
            statusDot.className = `status-dot ${type}`;
        }
        
        // Add message to chat
        function addMessage(content, type = 'system') {
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            messageDiv.textContent = content;
            messages.appendChild(messageDiv);
            messages.scrollTop = messages.scrollHeight;
        }
        
        // Connect to WebSocket
        function connect() {
            try {
                log('Attempting to connect...');
                updateStatus('Connecting...', '');
                
                websocket = new WebSocket('ws://localhost:8081');
                
                websocket.onopen = function() {
                    log('Connected to WebSocket server');
                    isConnected = true;
                    updateStatus('Connected', 'connected');
                    addMessage('🔗 Connected to Matrix network', 'system');
                };
                
                websocket.onmessage = function(event) {
                    try {
                        const data = JSON.parse(event.data);
                        if (data.type === 'chat') {
                            addMessage(data.message, 'ai');
                        } else if (data.type === 'system') {
                            addMessage(data.message, 'system');
                        }
                    } catch (error) {
                        log('Failed to parse message: ' + error.message, 'error');
                    }
                };
                
                websocket.onclose = function() {
                    log('WebSocket connection closed');
                    isConnected = false;
                    updateStatus('Disconnected', '');
                    addMessage('❌ Disconnected from Matrix network', 'system');
                };
                
                websocket.onerror = function(error) {
                    log('WebSocket error: ' + error, 'error');
                    updateStatus('Error', '');
                };
                
            } catch (error) {
                log('Failed to connect: ' + error.message, 'error');
                updateStatus('Connection Failed', '');
            }
        }
        
        // Disconnect from WebSocket
        function disconnect() {
            try {
                if (websocket) {
                    websocket.close();
                    websocket = null;
                }
                isConnected = false;
                updateStatus('Disconnected', '');
                log('Disconnected from WebSocket server');
            } catch (error) {
                log('Error during disconnect: ' + error.message, 'error');
            }
        }
        
        // Send message
        function sendMessage() {
            try {
                const message = messageInput.value.trim();
                if (!message) return;
                
                if (!isConnected) {
                    addMessage('⚠️ Not connected to server', 'system');
                    return;
                }
                
                const messageData = {
                    type: 'chat',
                    message: message,
                    timestamp: Date.now()
                };
                
                websocket.send(JSON.stringify(messageData));
                addMessage(message, 'user');
                messageInput.value = '';
                
                log('Message sent: ' + message);
                
            } catch (error) {
                log('Failed to send message: ' + error.message, 'error');
                addMessage('❌ Failed to send message', 'system');
            }
        }
        
        // Clear messages
        function clearMessages() {
            messages.innerHTML = '';
            addMessage('🗑️ Chat history cleared', 'system');
            log('Chat history cleared');
        }
        
        // Event listeners
        connectBtn.addEventListener('click', function(e) {
            e.preventDefault();
            log('Connect button clicked');
            connect();
        });
        
        disconnectBtn.addEventListener('click', function(e) {
            e.preventDefault();
            log('Disconnect button clicked');
            disconnect();
        });
        
        clearBtn.addEventListener('click', function(e) {
            e.preventDefault();
            log('Clear button clicked');
            clearMessages();
        });
        
        sendBtn.addEventListener('click', function(e) {
            e.preventDefault();
            log('Send button clicked');
            sendMessage();
        });
        
        messageInput.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                log('Enter key pressed');
                sendMessage();
            }
        });
        
        // Initialize
        log('Matrix Chat initialized');
        updateStatus('Ready', '');
    </script>
</body>
</html>'''
    
    try:
        with open('public/matrix_chat_fixed.html', 'w', encoding='utf-8') as f:
            f.write(fixed_html)
        print("✅ Fixed HTML file created: public/matrix_chat_fixed.html")
        return True
    except Exception as e:
        print(f"❌ Failed to create fixed HTML: {e}")
        return False

def main():
    """Main function"""
    print("🔧 Matrix Chat Quick Fix Tool")
    print("=" * 40)
    
    # Check if servers are running
    if not check_server_status():
        print("\n🚀 Starting servers...")
        if not start_servers():
            print("❌ Failed to start servers")
            return False
    
    # Create fixed HTML
    if not create_fixed_html():
        print("❌ Failed to create fixed HTML")
        return False
    
    print("\n✅ Quick fix completed!")
    print("📝 Next steps:")
    print("1. Open http://localhost:3000/matrix_chat_fixed.html")
    print("2. Click 'Connect' to establish connection")
    print("3. Test sending messages")
    print("4. Check browser console for detailed logs")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n🎉 Fix completed successfully!")
        else:
            print("\n❌ Fix failed!")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n⚠️ Fix interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1) 