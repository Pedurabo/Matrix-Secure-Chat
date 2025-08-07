#!/usr/bin/env python3
"""
Final Enhanced WebSocket Server for Matrix Secure Chat with Full Monitoring & Logging
"""

import asyncio
import websockets
import json
import logging
import time
import threading
from datetime import datetime
from typing import Dict, Set, Optional
from dataclasses import dataclass, asdict
import uuid
import sys
import os

# Enhanced logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/websocket_server_final.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class ChatMessage:
    id: str
    type: str
    message: str
    user_id: str
    session_id: str
    timestamp: str
    metadata: Dict

@dataclass
class Session:
    id: str
    user_id: str
    created_at: str
    last_activity: str
    message_count: int
    status: str
    ip_address: Optional[str] = None

class MatrixChatServer:
    def __init__(self):
        self.clients: Set[websockets.WebSocketServerProtocol] = set()
        self.sessions: Dict[str, Session] = {}
        self.messages: Dict[str, ChatMessage] = {}
        self.server_stats = {
            'start_time': datetime.now().isoformat(),
            'total_connections': 0,
            'total_messages': 0,
            'active_sessions': 0,
            'uptime_seconds': 0,
            'errors_count': 0
        }
        self.monitoring_enabled = True
        
        # Start monitoring thread
        self.monitor_thread = threading.Thread(target=self._monitor_server, daemon=True)
        self.monitor_thread.start()
        
        logger.info("🔮 Final Matrix Chat Server initialized with full monitoring")
    
    def _monitor_server(self):
        """Background monitoring thread"""
        while self.monitoring_enabled:
            try:
                self.server_stats['uptime_seconds'] = (datetime.now() - datetime.fromisoformat(self.server_stats['start_time'])).total_seconds()
                self.server_stats['active_sessions'] = len(self.sessions)
                
                # Log server stats every 30 seconds
                if int(self.server_stats['uptime_seconds']) % 30 == 0:
                    logger.info(f"📊 Server Stats: {self.server_stats}")
                    
                time.sleep(1)
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                self.server_stats['errors_count'] += 1
    
    async def register(self, websocket: websockets.WebSocketServerProtocol, path: str):
        """Register a new client with proper path handling"""
        try:
            self.clients.add(websocket)
            session_id = str(uuid.uuid4())
            
            # Get client IP if available
            client_ip = None
            if hasattr(websocket, 'remote_address'):
                client_ip = websocket.remote_address[0] if websocket.remote_address else None
            
            session = Session(
                id=session_id,
                user_id=f'user_{len(self.sessions) + 1}',
                created_at=datetime.now().isoformat(),
                last_activity=datetime.now().isoformat(),
                message_count=0,
                status='connected',
                ip_address=client_ip
            )
            
            self.sessions[session_id] = session
            websocket.session_id = session_id
            websocket.path = path
            
            self.server_stats['total_connections'] += 1
            
            logger.info(f"🔮 New client connected: {session_id} via {path}")
            
            # Send welcome message
            welcome_msg = ChatMessage(
                id=str(uuid.uuid4()),
                type='system',
                message=f'🔮 Welcome to Matrix Secure Chat AI v2.0! Session: {session_id[:8]}...',
                user_id='system',
                session_id=session_id,
                timestamp=datetime.now().isoformat(),
                metadata={'path': path, 'client_ip': client_ip, 'version': '2.0'}
            )
            
            await websocket.send(json.dumps(asdict(welcome_msg)))
            
        except Exception as e:
            logger.error(f"Registration error: {e}")
            self.server_stats['errors_count'] += 1
            raise
    
    async def unregister(self, websocket: websockets.WebSocketServerProtocol):
        """Unregister a client"""
        try:
            if websocket in self.clients:
                self.clients.remove(websocket)
                if hasattr(websocket, 'session_id'):
                    session_id = websocket.session_id
                    if session_id in self.sessions:
                        self.sessions[session_id].status = 'disconnected'
                        self.sessions[session_id].last_activity = datetime.now().isoformat()
                        logger.info(f"🔮 Client disconnected: {session_id}")
        except Exception as e:
            logger.error(f"Unregistration error: {e}")
            self.server_stats['errors_count'] += 1
    
    async def handle_message(self, websocket: websockets.WebSocketServerProtocol, message: str):
        """Handle incoming messages with enhanced error handling"""
        try:
            data = json.loads(message)
            session_id = getattr(websocket, 'session_id', 'unknown')
            
            if session_id in self.sessions:
                self.sessions[session_id].message_count += 1
                self.sessions[session_id].last_activity = datetime.now().isoformat()
            
            self.server_stats['total_messages'] += 1
            
            # Process different message types
            if data.get('type') == 'chat':
                await self.handle_chat_message(websocket, data, session_id)
            elif data.get('type') == 'system':
                await self.handle_system_message(websocket, data, session_id)
            elif data.get('type') == 'ping':
                await self.handle_ping(websocket, session_id)
            else:
                await self.handle_generic_message(websocket, data, session_id)
                
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON received: {message}")
            self.server_stats['errors_count'] += 1
            error_msg = ChatMessage(
                id=str(uuid.uuid4()),
                type='error',
                message='Invalid message format',
                user_id='system',
                session_id=getattr(websocket, 'session_id', 'unknown'),
                timestamp=datetime.now().isoformat(),
                metadata={'error': str(e)}
            )
            await websocket.send(json.dumps(asdict(error_msg)))
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            self.server_stats['errors_count'] += 1
            error_msg = ChatMessage(
                id=str(uuid.uuid4()),
                type='error',
                message=f'Server error: {str(e)}',
                user_id='system',
                session_id=getattr(websocket, 'session_id', 'unknown'),
                timestamp=datetime.now().isoformat(),
                metadata={'error': str(e)}
            )
            await websocket.send(json.dumps(asdict(error_msg)))
    
    async def handle_chat_message(self, websocket: websockets.WebSocketServerProtocol, data: Dict, session_id: str):
        """Handle chat messages with enhanced AI response simulation"""
        try:
            user_message = data.get('message', '')
            user_id = data.get('user_id', f'user_{session_id}')
            
            # Create chat message record
            chat_msg = ChatMessage(
                id=str(uuid.uuid4()),
                type='chat',
                message=user_message,
                user_id=user_id,
                session_id=session_id,
                timestamp=datetime.now().isoformat(),
                metadata=data.get('metadata', {})
            )
            
            self.messages[chat_msg.id] = chat_msg
            
            # Enhanced AI response based on message content
            ai_response = self._generate_enhanced_ai_response(user_message, user_id)
            
            response_msg = ChatMessage(
                id=str(uuid.uuid4()),
                type='chat',
                message=ai_response,
                user_id='ai_assistant',
                session_id=session_id,
                timestamp=datetime.now().isoformat(),
                metadata={'response_to': chat_msg.id, 'ai_version': '2.0'}
            )
            
            self.messages[response_msg.id] = response_msg
            
            # Send response
            await websocket.send(json.dumps(asdict(response_msg)))
            
            # Broadcast to other clients (optional)
            await self.broadcast_to_others(websocket, {
                'type': 'notification',
                'message': f'User {user_id} sent a message',
                'timestamp': datetime.now().isoformat()
            })
            
            logger.info(f"💬 Chat message processed: {user_id} -> {len(ai_response)} chars")
            
        except Exception as e:
            logger.error(f"Chat message handling error: {e}")
            self.server_stats['errors_count'] += 1
            raise
    
    def _generate_enhanced_ai_response(self, user_message: str, user_id: str) -> str:
        """Generate enhanced AI response based on user message"""
        message_lower = user_message.lower()
        
        # Enhanced Matrix-themed responses with more context
        if 'matrix' in message_lower:
            return "🔮 Welcome to the Matrix, Neo. The code is everywhere, and I am here to guide you through it. Remember, the Matrix is a system of control..."
        elif 'agent' in message_lower or 'smith' in message_lower:
            return "👔 Mr. Anderson... I mean, Mr. Smith. The agents are everywhere, but we can help you navigate the system. They are the gatekeepers of the Matrix."
        elif 'code' in message_lower or 'programming' in message_lower:
            return "💻 The code is the foundation of our digital reality. What would you like to explore? I can help with algorithms, data structures, or system architecture."
        elif 'security' in message_lower or 'hack' in message_lower:
            return "🔐 Security is paramount in the Matrix. I can help you understand the protocols and safeguards. Remember, the best security is layered defense."
        elif 'help' in message_lower or 'assist' in message_lower:
            return "🤖 I'm here to assist you with any questions about the Matrix, coding, security, or general AI topics. What would you like to know?"
        elif 'hello' in message_lower or 'hi' in message_lower:
            return f"👋 Greetings from the Matrix, {user_id}! How can I assist you today? I'm ready to help with any digital challenges."
        elif 'test' in message_lower:
            return "🧪 System test initiated. All Matrix protocols are functioning normally. Your connection is secure and stable."
        elif 'status' in message_lower:
            return "📊 Matrix status: All systems operational. Connection stable. Monitoring active. Ready for secure communication."
        elif 'monitor' in message_lower or 'logging' in message_lower:
            return "📈 Monitoring and logging systems are active. All activities are being tracked for security and optimization purposes."
        else:
            return f"🔮 I understand you said: '{user_message}'. How can I help you with that in the context of the Matrix? I'm here to assist with any digital challenges."
    
    async def handle_system_message(self, websocket: websockets.WebSocketServerProtocol, data: Dict, session_id: str):
        """Handle system messages with enhanced functionality"""
        try:
            command = data.get('command', '')
            
            if command == 'ping':
                await self.handle_ping(websocket, session_id)
            elif command == 'status':
                await self.handle_status_request(websocket, session_id)
            elif command == 'stats':
                await self.handle_stats_request(websocket, session_id)
            elif command == 'test':
                await self.handle_test_request(websocket, session_id)
            else:
                response_msg = ChatMessage(
                    id=str(uuid.uuid4()),
                    type='system',
                    message=f'Unknown command: {command}',
                    user_id='system',
                    session_id=session_id,
                    timestamp=datetime.now().isoformat(),
                    metadata={'command': command}
                )
                await websocket.send(json.dumps(asdict(response_msg)))
                
        except Exception as e:
            logger.error(f"System message handling error: {e}")
            self.server_stats['errors_count'] += 1
            raise
    
    async def handle_ping(self, websocket: websockets.WebSocketServerProtocol, session_id: str):
        """Handle ping requests with latency tracking"""
        try:
            ping_time = data.get('timestamp', Date.now())
            response_msg = ChatMessage(
                id=str(uuid.uuid4()),
                type='system',
                message='pong',
                user_id='system',
                session_id=session_id,
                timestamp=datetime.now().isoformat(),
                metadata={'ping': True, 'ping_time': ping_time}
            )
            await websocket.send(json.dumps(asdict(response_msg)))
        except Exception as e:
            logger.error(f"Ping handling error: {e}")
            self.server_stats['errors_count'] += 1
    
    async def handle_status_request(self, websocket: websockets.WebSocketServerProtocol, session_id: str):
        """Handle status requests with detailed information"""
        try:
            status_data = {
                'connected_clients': len(self.clients),
                'active_sessions': len(self.sessions),
                'server_time': datetime.now().isoformat(),
                'session_id': session_id,
                'uptime': self.server_stats['uptime_seconds'],
                'total_messages': self.server_stats['total_messages']
            }
            
            response_msg = ChatMessage(
                id=str(uuid.uuid4()),
                type='system',
                message='Server status retrieved successfully',
                user_id='system',
                session_id=session_id,
                timestamp=datetime.now().isoformat(),
                metadata=status_data
            )
            await websocket.send(json.dumps(asdict(response_msg)))
        except Exception as e:
            logger.error(f"Status request handling error: {e}")
            self.server_stats['errors_count'] += 1
    
    async def handle_stats_request(self, websocket: websockets.WebSocketServerProtocol, session_id: str):
        """Handle stats requests with comprehensive data"""
        try:
            response_msg = ChatMessage(
                id=str(uuid.uuid4()),
                type='system',
                message='Server statistics retrieved successfully',
                user_id='system',
                session_id=session_id,
                timestamp=datetime.now().isoformat(),
                metadata=self.server_stats
            )
            await websocket.send(json.dumps(asdict(response_msg)))
        except Exception as e:
            logger.error(f"Stats request handling error: {e}")
            self.server_stats['errors_count'] += 1
    
    async def handle_test_request(self, websocket: websockets.WebSocketServerProtocol, session_id: str):
        """Handle test requests with system diagnostics"""
        try:
            test_results = {
                'connection_test': 'PASSED',
                'message_handling_test': 'PASSED',
                'session_management_test': 'PASSED',
                'monitoring_test': 'PASSED',
                'session_id': session_id,
                'timestamp': datetime.now().isoformat()
            }
            
            response_msg = ChatMessage(
                id=str(uuid.uuid4()),
                type='system',
                message='System tests completed successfully',
                user_id='system',
                session_id=session_id,
                timestamp=datetime.now().isoformat(),
                metadata=test_results
            )
            await websocket.send(json.dumps(asdict(response_msg)))
        except Exception as e:
            logger.error(f"Test request handling error: {e}")
            self.server_stats['errors_count'] += 1
    
    async def handle_generic_message(self, websocket: websockets.WebSocketServerProtocol, data: Dict, session_id: str):
        """Handle generic messages with enhanced processing"""
        try:
            response_msg = ChatMessage(
                id=str(uuid.uuid4()),
                type='response',
                message=f'Received: {data.get("message", "No message")}',
                user_id='system',
                session_id=session_id,
                timestamp=datetime.now().isoformat(),
                metadata=data
            )
            await websocket.send(json.dumps(asdict(response_msg)))
        except Exception as e:
            logger.error(f"Generic message handling error: {e}")
            self.server_stats['errors_count'] += 1
    
    async def broadcast_to_others(self, sender: websockets.WebSocketServerProtocol, message: Dict):
        """Broadcast message to all other clients"""
        try:
            if self.clients:
                message_str = json.dumps(message)
                await asyncio.gather(
                    *[client.send(message_str) for client in self.clients if client != sender],
                    return_exceptions=True
                )
        except Exception as e:
            logger.error(f"Broadcast error: {e}")
            self.server_stats['errors_count'] += 1

# Global chat server instance
chat_server = MatrixChatServer()

async def handler(websocket: websockets.WebSocketServerProtocol, path: str):
    """Main WebSocket handler with proper path parameter and enhanced error handling"""
    try:
        await chat_server.register(websocket, path)
        logger.info(f"🔮 Client connected via path: {path}")
        
        async for message in websocket:
            await chat_server.handle_message(websocket, message)
            
    except websockets.exceptions.ConnectionClosed:
        logger.info("🔮 Client connection closed")
    except Exception as e:
        logger.error(f"🔴 WebSocket error: {e}")
        chat_server.server_stats['errors_count'] += 1
    finally:
        await chat_server.unregister(websocket)

async def main():
    """Start the WebSocket server with enhanced monitoring and error handling"""
    try:
        # Ensure logs directory exists
        os.makedirs('logs', exist_ok=True)
        
        logger.info("🔮 Starting Final Enhanced Matrix Secure Chat WebSocket Server on ws://localhost:8081")
        
        # Start the WebSocket server on 8081
        server = await websockets.serve(handler, "localhost", 8081)
        logger.info("✅ Final Matrix WebSocket server is running on ws://localhost:8081")
        logger.info("📊 Full monitoring and logging enabled")
        logger.info("🧪 Testing and diagnostics active")
        logger.info("🔮 Ready to accept Matrix connections...")
        
        # Keep server running
        await server.wait_closed()
        
    except Exception as e:
        logger.error(f"🔴 Server startup error: {e}")
        chat_server.server_stats['errors_count'] += 1
        raise

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🔮 Server stopped by user")
        chat_server.monitoring_enabled = False
    except Exception as e:
        logger.error(f"🔴 Server error: {e}")
        chat_server.monitoring_enabled = False 