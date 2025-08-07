#!/usr/bin/env python3
"""
Simple Working WebSocket Server for Matrix Chat
"""

import asyncio
import websockets
import json
import logging
import os
from datetime import datetime
from typing import Dict, Set

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/websocket_server.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SimpleChatServer:
    def __init__(self):
        self.clients: Set[websockets.WebSocketServerProtocol] = set()
        self.messages = []
        
    async def register(self, websocket: websockets.WebSocketServerProtocol):
        """Register a new client"""
        self.clients.add(websocket)
        logger.info(f"🔮 Client connected. Total clients: {len(self.clients)}")
        
        # Send welcome message
        welcome_msg = {
            'type': 'system',
            'message': 'Welcome to the Matrix! Connection established.',
            'timestamp': datetime.now().isoformat()
        }
        await websocket.send(json.dumps(welcome_msg))
        
    async def unregister(self, websocket: websockets.WebSocketServerProtocol):
        """Unregister a client"""
        self.clients.discard(websocket)
        logger.info(f"🔮 Client disconnected. Total clients: {len(self.clients)}")
        
    async def handle_message(self, websocket: websockets.WebSocketServerProtocol, message: str):
        """Handle incoming messages"""
        try:
            data = json.loads(message)
            msg_type = data.get('type', 'chat')
            
            if msg_type == 'chat':
                await self.handle_chat_message(websocket, data)
            elif msg_type == 'system':
                await self.handle_system_message(websocket, data)
            elif msg_type == 'ping':
                await self.handle_ping(websocket)
            else:
                await self.handle_generic_message(websocket, data)
                
        except json.JSONDecodeError:
            logger.error("Invalid JSON received")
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
    
    async def handle_chat_message(self, websocket: websockets.WebSocketServerProtocol, data: Dict):
        """Handle chat messages"""
        user_message = data.get('message', '')
        user_id = data.get('user_id', 'anonymous')
        
        # Generate AI response
        ai_response = self.generate_ai_response(user_message, user_id)
        
        # Send response back to sender
        response_msg = {
            'type': 'chat',
            'message': ai_response,
            'user_id': 'ai_assistant',
            'timestamp': datetime.now().isoformat()
        }
        await websocket.send(json.dumps(response_msg))
        
        # Broadcast to other clients
        broadcast_msg = {
            'type': 'notification',
            'message': f'User {user_id} sent a message',
            'timestamp': datetime.now().isoformat()
        }
        await self.broadcast_to_others(websocket, broadcast_msg)
        
        logger.info(f"💬 Chat message: {user_id} -> {len(ai_response)} chars")
    
    async def handle_system_message(self, websocket: websockets.WebSocketServerProtocol, data: Dict):
        """Handle system messages"""
        command = data.get('command', '')
        
        if command == 'ping':
            await self.handle_ping(websocket)
        elif command == 'status':
            status_msg = {
                'type': 'system',
                'message': f'Server status: OK. Connected clients: {len(self.clients)}',
                'timestamp': datetime.now().isoformat()
            }
            await websocket.send(json.dumps(status_msg))
        else:
            response_msg = {
                'type': 'system',
                'message': f'System command received: {command}',
                'timestamp': datetime.now().isoformat()
            }
            await websocket.send(json.dumps(response_msg))
    
    async def handle_ping(self, websocket: websockets.WebSocketServerProtocol):
        """Handle ping messages"""
        pong_msg = {
            'type': 'pong',
            'timestamp': datetime.now().isoformat()
        }
        await websocket.send(json.dumps(pong_msg))
    
    async def handle_generic_message(self, websocket: websockets.WebSocketServerProtocol, data: Dict):
        """Handle generic messages"""
        response_msg = {
            'type': 'response',
            'message': f'Received: {data.get("message", "No message")}',
            'timestamp': datetime.now().isoformat()
        }
        await websocket.send(json.dumps(response_msg))
    
    def generate_ai_response(self, user_message: str, user_id: str) -> str:
        """Generate AI response"""
        message_lower = user_message.lower()
        
        if 'matrix' in message_lower:
            return "🔮 Welcome to the Matrix, Neo. The code is everywhere, and I am here to guide you through it."
        elif 'agent' in message_lower or 'smith' in message_lower:
            return "👔 Mr. Anderson... The agents are everywhere, but we can help you navigate the system."
        elif 'code' in message_lower or 'programming' in message_lower:
            return "💻 The code is the foundation of our digital reality. What would you like to explore?"
        elif 'security' in message_lower or 'hack' in message_lower:
            return "🔐 Security is paramount in the Matrix. I can help you understand the protocols and safeguards."
        elif 'help' in message_lower or 'assist' in message_lower:
            return "🤖 I'm here to assist you with any questions about the Matrix, coding, security, or general AI topics."
        elif 'hello' in message_lower or 'hi' in message_lower:
            return f"👋 Greetings from the Matrix, {user_id}! How can I assist you today?"
        elif 'test' in message_lower:
            return "🧪 System test initiated. All Matrix protocols are functioning normally."
        elif 'status' in message_lower:
            return "📊 Matrix status: All systems operational. Connection stable. Ready for secure communication."
        else:
            return f"🤖 I understand you said: '{user_message}'. How can I help you with that in the context of the Matrix?"
    
    async def broadcast_to_others(self, sender: websockets.WebSocketServerProtocol, message: Dict):
        """Broadcast message to all other clients"""
        if self.clients:
            message_str = json.dumps(message)
            await asyncio.gather(
                *[client.send(message_str) for client in self.clients if client != sender],
                return_exceptions=True
            )

# Global server instance
chat_server = SimpleChatServer()

async def handler(websocket, path):
    """WebSocket handler"""
    await chat_server.register(websocket)
    try:
        async for message in websocket:
            await chat_server.handle_message(websocket, message)
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        await chat_server.unregister(websocket)

async def main():
    """Start the WebSocket server"""
    try:
        # Ensure logs directory exists
        os.makedirs('logs', exist_ok=True)
        
        logger.info("🔮 Starting Simple Matrix WebSocket Server on ws://localhost:8081")
        
        # Start server
        async with websockets.serve(handler, "localhost", 8081):
            logger.info("✅ Simple Matrix WebSocket server is running on ws://localhost:8081")
            logger.info("🔮 Ready to accept connections...")
            await asyncio.Future()  # run forever
            
    except Exception as e:
        logger.error(f"🔴 Server error: {e}")
        raise

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🔮 Server stopped by user")
    except Exception as e:
        logger.error(f"🔴 Server error: {e}") 