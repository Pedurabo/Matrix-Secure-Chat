#!/usr/bin/env python3
"""
Simple WebSocket Server for Secure Chat
"""

import asyncio
import websockets
import json
import logging
from datetime import datetime
from typing import Dict, Set

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChatServer:
    def __init__(self):
        self.clients: Set[websockets.WebSocketServerProtocol] = set()
        self.sessions: Dict[str, Dict] = {}
        
    async def register(self, websocket: websockets.WebSocketServerProtocol):
        """Register a new client"""
        self.clients.add(websocket)
        session_id = f"session_{len(self.sessions) + 1}"
        
        session = {
            'id': session_id,
            'user_id': f'user_{len(self.sessions) + 1}',
            'created_at': datetime.now().isoformat(),
            'message_count': 0,
            'last_activity': datetime.now().isoformat()
        }
        
        self.sessions[session_id] = session
        websocket.session_id = session_id
        
        logger.info(f"New client connected: {session_id}")
        
        # Send welcome message
        welcome_msg = {
            'type': 'system',
            'message': f'Welcome to Secure Chat AI! Session: {session_id}',
            'session_id': session_id,
            'timestamp': datetime.now().isoformat()
        }
        
        await websocket.send(json.dumps(welcome_msg))
        
    async def unregister(self, websocket: websockets.WebSocketServerProtocol):
        """Unregister a client"""
        if websocket in self.clients:
            self.clients.remove(websocket)
            if hasattr(websocket, 'session_id'):
                session_id = websocket.session_id
                if session_id in self.sessions:
                    del self.sessions[session_id]
                logger.info(f"Client disconnected: {session_id}")
    
    async def handle_message(self, websocket: websockets.WebSocketServerProtocol, message: str):
        """Handle incoming messages"""
        try:
            data = json.loads(message)
            session_id = getattr(websocket, 'session_id', 'unknown')
            
            if session_id in self.sessions:
                self.sessions[session_id]['message_count'] += 1
                self.sessions[session_id]['last_activity'] = datetime.now().isoformat()
            
            # Process different message types
            if data.get('type') == 'chat':
                await self.handle_chat_message(websocket, data, session_id)
            elif data.get('type') == 'system':
                await self.handle_system_message(websocket, data, session_id)
            else:
                await self.handle_generic_message(websocket, data, session_id)
                
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON received: {message}")
            error_msg = {
                'type': 'error',
                'message': 'Invalid message format',
                'timestamp': datetime.now().isoformat()
            }
            await websocket.send(json.dumps(error_msg))
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            error_msg = {
                'type': 'error',
                'message': f'Server error: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }
            await websocket.send(json.dumps(error_msg))
    
    async def handle_chat_message(self, websocket: websockets.WebSocketServerProtocol, data: Dict, session_id: str):
        """Handle chat messages"""
        user_message = data.get('message', '')
        user_id = data.get('user_id', f'user_{session_id}')
        
        # Echo the message back (simple response for now)
        response = {
            'type': 'chat',
            'message': f'AI Response: I received your message: "{user_message}"',
            'user_id': 'ai_assistant',
            'timestamp': datetime.now().isoformat(),
            'session_id': session_id
        }
        
        await websocket.send(json.dumps(response))
        
        # Broadcast to other clients (optional)
        await self.broadcast_to_others(websocket, {
            'type': 'notification',
            'message': f'User {user_id} sent a message',
            'timestamp': datetime.now().isoformat()
        })
    
    async def handle_system_message(self, websocket: websockets.WebSocketServerProtocol, data: Dict, session_id: str):
        """Handle system messages"""
        command = data.get('command', '')
        
        if command == 'ping':
            response = {
                'type': 'system',
                'command': 'pong',
                'timestamp': datetime.now().isoformat()
            }
            await websocket.send(json.dumps(response))
        elif command == 'status':
            response = {
                'type': 'system',
                'command': 'status',
                'data': {
                    'connected_clients': len(self.clients),
                    'active_sessions': len(self.sessions),
                    'server_time': datetime.now().isoformat()
                },
                'timestamp': datetime.now().isoformat()
            }
            await websocket.send(json.dumps(response))
        else:
            response = {
                'type': 'system',
                'command': 'unknown',
                'message': f'Unknown command: {command}',
                'timestamp': datetime.now().isoformat()
            }
            await websocket.send(json.dumps(response))
    
    async def handle_generic_message(self, websocket: websockets.WebSocketServerProtocol, data: Dict, session_id: str):
        """Handle generic messages"""
        response = {
            'type': 'response',
            'message': f'Received: {data.get("message", "No message")}',
            'timestamp': datetime.now().isoformat(),
            'session_id': session_id
        }
        await websocket.send(json.dumps(response))
    
    async def broadcast_to_others(self, sender: websockets.WebSocketServerProtocol, message: Dict):
        """Broadcast message to all other clients"""
        if self.clients:
            message_str = json.dumps(message)
            await asyncio.gather(
                *[client.send(message_str) for client in self.clients if client != sender],
                return_exceptions=True
            )

# Global chat server instance
chat_server = ChatServer()

async def handler(websocket: websockets.WebSocketServerProtocol, path: str):
    """Main WebSocket handler"""
    await chat_server.register(websocket)
    try:
        async for message in websocket:
            await chat_server.handle_message(websocket, message)
    except websockets.exceptions.ConnectionClosed:
        logger.info("Client connection closed")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        await chat_server.unregister(websocket)

async def main():
    """Start the WebSocket server"""
    logger.info("Starting Secure Chat WebSocket Server on ws://localhost:8081")
    
    # Start the WebSocket server on 8081 (avoid clashes with 8080)
    async with websockets.serve(handler, "localhost", 8081):
        logger.info("WebSocket server is running on ws://localhost:8081")
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}") 