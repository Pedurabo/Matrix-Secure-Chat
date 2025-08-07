#!/usr/bin/env python3
"""
Simple Matrix WebSocket Server
"""

import asyncio
import websockets
import json
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimpleMatrixServer:
    def __init__(self):
        self.clients = set()
        self.sessions = {}
        
    async def register(self, websocket):
        """Register a new client"""
        self.clients.add(websocket)
        session_id = f"matrix_{len(self.sessions) + 1}"
        
        session = {
            'id': session_id,
            'user_id': f'user_{len(self.sessions) + 1}',
            'created_at': datetime.now().isoformat(),
            'message_count': 0
        }
        
        self.sessions[session_id] = session
        websocket.session_id = session_id
        
        logger.info(f"🔮 New Matrix connection: {session_id}")
        
        # Send welcome message
        welcome_msg = {
            'type': 'system',
            'message': f'🔮 Welcome to the Matrix! Session: {session_id}',
            'session_id': session_id,
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            await websocket.send(json.dumps(welcome_msg))
        except Exception as e:
            logger.error(f"Error sending welcome: {e}")
        
    async def unregister(self, websocket):
        """Unregister a client"""
        if websocket in self.clients:
            self.clients.remove(websocket)
            if hasattr(websocket, 'session_id'):
                session_id = websocket.session_id
                if session_id in self.sessions:
                    del self.sessions[session_id]
                logger.info(f"🔮 Matrix connection closed: {session_id}")
    
    async def handle_message(self, websocket, message):
        """Handle incoming messages"""
        try:
            data = json.loads(message)
            session_id = getattr(websocket, 'session_id', 'unknown')
            
            if session_id in self.sessions:
                self.sessions[session_id]['message_count'] += 1
            
            # Process message
            if data.get('type') == 'chat':
                await self.handle_chat_message(websocket, data, session_id)
            elif data.get('type') == 'system':
                await self.handle_system_message(websocket, data, session_id)
            else:
                await self.handle_generic_message(websocket, data, session_id)
                
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON: {message}")
            error_msg = {
                'type': 'error',
                'message': '🔴 Invalid message format',
                'timestamp': datetime.now().isoformat()
            }
            try:
                await websocket.send(json.dumps(error_msg))
            except Exception as e:
                logger.error(f"Error sending error: {e}")
        except Exception as e:
            logger.error(f"Error handling message: {e}")
    
    async def handle_chat_message(self, websocket, data, session_id):
        """Handle chat messages"""
        user_message = data.get('message', '')
        
        # Matrix-themed responses
        responses = [
            f"🔮 The Matrix processes: '{user_message}'. The code flows...",
            f"💚 Digital realm echoes: '{user_message}'. System responds...",
            f"🌐 Welcome to reality. Message: '{user_message}' received.",
            f"⚡ Green code flows. Input: '{user_message}' processed.",
            f"🔐 Secure transmission. Message: '{user_message}' acknowledged."
        ]
        
        import random
        ai_response = random.choice(responses)
        
        response = {
            'type': 'chat',
            'message': ai_response,
            'user_id': 'matrix_ai',
            'timestamp': datetime.now().isoformat(),
            'session_id': session_id
        }
        
        try:
            await websocket.send(json.dumps(response))
            logger.info(f"🔮 AI response sent to {session_id}")
        except Exception as e:
            logger.error(f"Error sending response: {e}")
    
    async def handle_system_message(self, websocket, data, session_id):
        """Handle system messages"""
        command = data.get('command', '')
        
        if command == 'ping':
            response = {
                'type': 'system',
                'command': 'pong',
                'message': '🔮 Matrix alive',
                'timestamp': datetime.now().isoformat()
            }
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
        else:
            response = {
                'type': 'system',
                'command': 'unknown',
                'message': f'🔴 Unknown command: {command}',
                'timestamp': datetime.now().isoformat()
            }
        
        try:
            await websocket.send(json.dumps(response))
        except Exception as e:
            logger.error(f"Error sending system response: {e}")
    
    async def handle_generic_message(self, websocket, data, session_id):
        """Handle generic messages"""
        response = {
            'type': 'response',
            'message': f'🔮 Matrix received: {data.get("message", "No message")}',
            'timestamp': datetime.now().isoformat(),
            'session_id': session_id
        }
        try:
            await websocket.send(json.dumps(response))
        except Exception as e:
            logger.error(f"Error sending generic response: {e}")

# Global server instance
matrix_server = SimpleMatrixServer()

async def handler(websocket, path):
    """WebSocket handler"""
    await matrix_server.register(websocket)
    try:
        async for message in websocket:
            await matrix_server.handle_message(websocket, message)
    except websockets.exceptions.ConnectionClosed:
        logger.info("🔮 Connection closed normally")
    except Exception as e:
        logger.error(f"🔮 WebSocket error: {e}")
    finally:
        await matrix_server.unregister(websocket)

async def main():
    """Start the server"""
    logger.info("🔮 Starting Matrix WebSocket Server on ws://localhost:8080")
    
    try:
        async with websockets.serve(handler, "localhost", 8080):
            logger.info("✅ Matrix server running on ws://localhost:8080")
            await asyncio.Future()  # run forever
    except Exception as e:
        logger.error(f"🔴 Server error: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🔮 Server stopped by user")
    except Exception as e:
        logger.error(f"🔴 Server error: {e}") 