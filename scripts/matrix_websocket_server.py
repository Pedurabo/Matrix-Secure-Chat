#!/usr/bin/env python3
"""
Matrix-Themed WebSocket Server for Secure Chat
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

class MatrixChatServer:
    def __init__(self):
        self.clients: Set[websockets.WebSocketServerProtocol] = set()
        self.sessions: Dict[str, Dict] = {}
        
    async def register(self, websocket: websockets.WebSocketServerProtocol):
        """Register a new client"""
        self.clients.add(websocket)
        session_id = f"matrix_session_{len(self.sessions) + 1}"
        
        session = {
            'id': session_id,
            'user_id': f'matrix_user_{len(self.sessions) + 1}',
            'created_at': datetime.now().isoformat(),
            'message_count': 0,
            'last_activity': datetime.now().isoformat(),
            'matrix_level': 'green'
        }
        
        self.sessions[session_id] = session
        websocket.session_id = session_id
        
        logger.info(f"🔮 New Matrix connection: {session_id}")
        
        # Send Matrix-themed welcome message
        welcome_msg = {
            'type': 'system',
            'message': f'🔮 Welcome to the Matrix, Neo! Session: {session_id}',
            'session_id': session_id,
            'timestamp': datetime.now().isoformat(),
            'matrix_theme': True
        }
        
        try:
            await websocket.send(json.dumps(welcome_msg))
        except Exception as e:
            logger.error(f"Error sending welcome message: {e}")
        
    async def unregister(self, websocket: websockets.WebSocketServerProtocol):
        """Unregister a client"""
        if websocket in self.clients:
            self.clients.remove(websocket)
            if hasattr(websocket, 'session_id'):
                session_id = websocket.session_id
                if session_id in self.sessions:
                    del self.sessions[session_id]
                logger.info(f"🔮 Matrix connection closed: {session_id}")
    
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
                'message': '🔴 Invalid message format in the Matrix',
                'timestamp': datetime.now().isoformat(),
                'matrix_theme': True
            }
            try:
                await websocket.send(json.dumps(error_msg))
            except Exception as e:
                logger.error(f"Error sending error message: {e}")
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            error_msg = {
                'type': 'error',
                'message': f'🔴 Matrix error: {str(e)}',
                'timestamp': datetime.now().isoformat(),
                'matrix_theme': True
            }
            try:
                await websocket.send(json.dumps(error_msg))
            except Exception as send_error:
                logger.error(f"Error sending error message: {send_error}")
    
    async def handle_chat_message(self, websocket: websockets.WebSocketServerProtocol, data: Dict, session_id: str):
        """Handle chat messages with Matrix theme"""
        user_message = data.get('message', '')
        user_id = data.get('user_id', f'matrix_user_{session_id}')
        
        # Matrix-themed AI responses
        matrix_responses = [
            f"🔮 The Matrix has processed your message: '{user_message}'. The code is flowing...",
            f"💚 In the digital realm, your words echo: '{user_message}'. The system responds...",
            f"🌐 Welcome to the real world. Your message '{user_message}' has been received by the Matrix AI.",
            f"⚡ The green code flows through the system. Your input: '{user_message}' has been processed.",
            f"🔐 Secure transmission confirmed. Message: '{user_message}' received and acknowledged."
        ]
        
        import random
        ai_response = random.choice(matrix_responses)
        
        response = {
            'type': 'chat',
            'message': ai_response,
            'user_id': 'matrix_ai',
            'timestamp': datetime.now().isoformat(),
            'session_id': session_id,
            'matrix_theme': True
        }
        
        try:
            await websocket.send(json.dumps(response))
            logger.info(f"🔮 Matrix AI response sent to {session_id}")
        except Exception as e:
            logger.error(f"Error sending chat response: {e}")
    
    async def handle_system_message(self, websocket: websockets.WebSocketServerProtocol, data: Dict, session_id: str):
        """Handle system messages"""
        command = data.get('command', '')
        
        if command == 'ping':
            response = {
                'type': 'system',
                'command': 'pong',
                'message': '🔮 Matrix connection alive',
                'timestamp': datetime.now().isoformat(),
                'matrix_theme': True
            }
        elif command == 'status':
            response = {
                'type': 'system',
                'command': 'status',
                'data': {
                    'connected_clients': len(self.clients),
                    'active_sessions': len(self.sessions),
                    'server_time': datetime.now().isoformat(),
                    'matrix_status': 'operational'
                },
                'timestamp': datetime.now().isoformat(),
                'matrix_theme': True
            }
        else:
            response = {
                'type': 'system',
                'command': 'unknown',
                'message': f'🔴 Unknown Matrix command: {command}',
                'timestamp': datetime.now().isoformat(),
                'matrix_theme': True
            }
        
        try:
            await websocket.send(json.dumps(response))
        except Exception as e:
            logger.error(f"Error sending system response: {e}")
    
    async def handle_generic_message(self, websocket: websockets.WebSocketServerProtocol, data: Dict, session_id: str):
        """Handle generic messages"""
        response = {
            'type': 'response',
            'message': f'🔮 Matrix received: {data.get("message", "No message")}',
            'timestamp': datetime.now().isoformat(),
            'session_id': session_id,
            'matrix_theme': True
        }
        try:
            await websocket.send(json.dumps(response))
        except Exception as e:
            logger.error(f"Error sending generic response: {e}")

# Global chat server instance
matrix_server = MatrixChatServer()

async def handler(websocket, path):
    """Main WebSocket handler with correct signature"""
    await matrix_server.register(websocket)
    try:
        async for message in websocket:
            await matrix_server.handle_message(websocket, message)
    except websockets.exceptions.ConnectionClosed:
        logger.info("🔮 Matrix connection closed normally")
    except Exception as e:
        logger.error(f"🔮 Matrix WebSocket error: {e}")
    finally:
        await matrix_server.unregister(websocket)

async def main():
    """Start the Matrix WebSocket server"""
    logger.info("🔮 Starting Matrix Secure Chat WebSocket Server on ws://localhost:8080")
    
    # Start the WebSocket server with proper error handling
    try:
        async with websockets.serve(handler, "localhost", 8080):
            logger.info("✅ Matrix WebSocket server is running on ws://localhost:8080")
            await asyncio.Future()  # run forever
    except Exception as e:
        logger.error(f"🔴 Failed to start Matrix server: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🔮 Matrix server stopped by user")
    except Exception as e:
        logger.error(f"🔴 Matrix server error: {e}") 