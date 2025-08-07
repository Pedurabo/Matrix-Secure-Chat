#!/usr/bin/env python3
"""
Chat AI Bridge - Python Service for Secure Chat AI Integration
Provides a bridge between PHP chat server and Python AI components.
Handles Transformer inference and Prompt Engineering Layer processing.
"""

import asyncio
import json
import logging
import socket
import sys
import threading
import time
from typing import Dict, Any, Optional
import uvloop
import websockets
from concurrent.futures import ThreadPoolExecutor

# Import our AI components
try:
    from transformer_decoder import SecureDecoderTransformer, TransformerTokenizer
    from prompt_engineering_layer import PromptEngineeringLayer, RoleType
    from advanced_features_integration import AdvancedFeatures
except ImportError as e:
    logging.error(f"Failed to import AI components: {e}")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/chat_ai_bridge.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ChatAIBridge:
    """
    Bridge service that connects PHP chat server with Python AI components.
    Provides high-performance AI inference and prompt processing.
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.is_running = False
        self.executor = ThreadPoolExecutor(max_workers=4)
        
        # Initialize AI components
        self.transformer_model = None
        self.tokenizer = None
        self.prompt_layer = None
        self.advanced_features = None
        
        # Connection management
        self.php_connections = set()
        self.active_sessions = {}
        
        # Performance metrics
        self.metrics = {
            'requests_processed': 0,
            'total_inference_time': 0.0,
            'errors': 0,
            'active_sessions': 0
        }
        
        self._initialize_ai_components()
    
    def _initialize_ai_components(self):
        """Initialize the AI transformer and prompt engineering components"""
        try:
            logger.info("Initializing AI components...")
            
            # Initialize tokenizer
            vocab_size = self.config.get('vocab_size', 10000)
            self.tokenizer = TransformerTokenizer(vocab_size)
            
            # Initialize transformer model
            model_config = self.config.get('transformer', {})
            self.transformer_model = SecureDecoderTransformer(
                vocab_size=vocab_size,
                d_model=model_config.get('d_model', 512),
                n_heads=model_config.get('n_heads', 8),
                n_layers=model_config.get('n_layers', 6),
                d_ff=model_config.get('d_ff', 2048),
                max_len=model_config.get('max_len', 1024),
                dropout=model_config.get('dropout', 0.1)
            )
            
            # Initialize prompt engineering layer
            self.prompt_layer = PromptEngineeringLayer()
            
            # Initialize advanced features
            self.advanced_features = AdvancedFeatures()
            
            logger.info("AI components initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize AI components: {e}")
            raise
    
    async def start_server(self):
        """Start the WebSocket server for PHP integration"""
        self.is_running = True
        
        host = self.config.get('host', 'localhost')
        port = self.config.get('port', 8765)
        
        logger.info(f"Starting Chat AI Bridge server on {host}:{port}")
        
        try:
            # Start WebSocket server
            server = await websockets.serve(
                self.handle_php_connection,
                host,
                port,
                ping_interval=30,
                ping_timeout=10,
                max_size=1024*1024  # 1MB max message size
            )
            
            logger.info("Chat AI Bridge server started successfully")
            
            # Start background tasks
            asyncio.create_task(self.cleanup_sessions())
            asyncio.create_task(self.log_metrics())
            
            # Keep server running
            await server.wait_closed()
            
        except Exception as e:
            logger.error(f"Server startup failed: {e}")
            raise
    
    async def handle_php_connection(self, websocket, path):
        """Handle incoming connections from PHP chat server"""
        client_id = f"{websocket.remote_address[0]}:{websocket.remote_address[1]}"
        logger.info(f"PHP connection established: {client_id}")
        
        self.php_connections.add(websocket)
        
        try:
            async for message in websocket:
                await self.process_php_message(websocket, message)
                
        except websockets.exceptions.ConnectionClosed:
            logger.info(f"PHP connection closed: {client_id}")
        except Exception as e:
            logger.error(f"Error handling PHP connection {client_id}: {e}")
        finally:
            self.php_connections.discard(websocket)
    
    async def process_php_message(self, websocket, message: str):
        """Process incoming message from PHP chat server"""
        try:
            data = json.loads(message)
            request_type = data.get('type')
            request_id = data.get('request_id')
            
            logger.debug(f"Processing request: {request_type} (ID: {request_id})")
            
            start_time = time.time()
            
            # Route request to appropriate handler
            if request_type == 'generate_response':
                response = await self.handle_generate_response(data)
            elif request_type == 'process_prompt':
                response = await self.handle_process_prompt(data)
            elif request_type == 'create_session':
                response = await self.handle_create_session(data)
            elif request_type == 'switch_role':
                response = await self.handle_switch_role(data)
            elif request_type == 'end_session':
                response = await self.handle_end_session(data)
            elif request_type == 'get_status':
                response = await self.handle_get_status(data)
            elif request_type == 'advanced_features':
                response = await self.handle_advanced_features(data)
            else:
                response = {
                    'success': False,
                    'error': f'Unknown request type: {request_type}'
                }
            
            # Add metadata
            processing_time = time.time() - start_time
            response.update({
                'request_id': request_id,
                'processing_time': processing_time,
                'timestamp': time.time()
            })
            
            # Update metrics
            self.metrics['requests_processed'] += 1
            self.metrics['total_inference_time'] += processing_time
            
            # Send response
            await websocket.send(json.dumps(response))
            
        except json.JSONDecodeError:
            logger.error("Invalid JSON received from PHP")
            await self.send_error_response(websocket, "Invalid JSON format")
        except Exception as e:
            logger.error(f"Error processing PHP message: {e}")
            self.metrics['errors'] += 1
            await self.send_error_response(websocket, str(e))
    
    async def handle_generate_response(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle text generation request"""
        try:
            prompt = data.get('prompt', '')
            options = data.get('options', {})
            
            if not prompt:
                return {'success': False, 'error': 'Empty prompt provided'}
            
            # Tokenize input
            token_ids = self.tokenizer.encode(prompt)
            if len(token_ids) > self.transformer_model.max_len:
                token_ids = token_ids[-self.transformer_model.max_len:]
            
            # Generate response using transformer
            import torch
            input_tensor = torch.tensor([token_ids])
            
            # Generate tokens
            max_new_tokens = options.get('max_tokens', 50)
            temperature = options.get('temperature', 0.8)
            top_k = options.get('top_k', 50)
            top_p = options.get('top_p', 0.95)
            
            generated_tokens = self.transformer_model.generate_step_by_step(
                input_tensor[:, :-1],  # Remove EOS token
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_k=top_k,
                top_p=top_p
            )
            
            # Decode response
            generated_text = self.tokenizer.decode(generated_tokens)
            
            # Calculate confidence (simplified)
            confidence = min(0.95, 0.6 + (len(generated_tokens) / max_new_tokens) * 0.3)
            
            return {
                'success': True,
                'text': generated_text,
                'confidence': confidence,
                'tokens_used': len(generated_tokens),
                'prompt_tokens': len(token_ids)
            }
            
        except Exception as e:
            logger.error(f"Text generation error: {e}")
            return {'success': False, 'error': str(e)}
    
    async def handle_process_prompt(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle prompt processing through prompt engineering layer"""
        try:
            session_id = data.get('session_id')
            user_input = data.get('user_input', '')
            template_name = data.get('template', 'basic_conversation')
            
            if not session_id:
                return {'success': False, 'error': 'Session ID required'}
            
            # Process through prompt layer
            result = self.prompt_layer.process_user_input(
                session_id, 
                user_input, 
                template_name
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Prompt processing error: {e}")
            return {'success': False, 'error': str(e)}
    
    async def handle_create_session(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle session creation"""
        try:
            user_id = data.get('user_id')
            role_type = data.get('role_type', 'assistant')
            security_context = data.get('security_context', {})
            
            if not user_id:
                return {'success': False, 'error': 'User ID required'}
            
            # Map string role to enum
            role_mapping = {
                'assistant': RoleType.ASSISTANT,
                'security_analyst': RoleType.SECURITY_ANALYST,
                'technical_support': RoleType.TECHNICAL_SUPPORT,
                'penetration_tester': RoleType.PENETRATION_TESTER,
                'system_admin': RoleType.SYSTEM_ADMIN
            }
            
            role_enum = role_mapping.get(role_type, RoleType.ASSISTANT)
            
            # Create session
            session_id = self.prompt_layer.create_session(
                user_id, 
                role_enum, 
                security_context
            )
            
            # Track session
            self.active_sessions[session_id] = {
                'user_id': user_id,
                'role_type': role_type,
                'created_at': time.time(),
                'last_activity': time.time()
            }
            
            self.metrics['active_sessions'] = len(self.active_sessions)
            
            return {
                'success': True,
                'session_id': session_id,
                'role_type': role_type
            }
            
        except Exception as e:
            logger.error(f"Session creation error: {e}")
            return {'success': False, 'error': str(e)}
    
    async def handle_switch_role(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle role switching"""
        try:
            session_id = data.get('session_id')
            new_role = data.get('new_role')
            
            if not session_id or not new_role:
                return {'success': False, 'error': 'Session ID and new role required'}
            
            # Map string role to enum
            role_mapping = {
                'assistant': RoleType.ASSISTANT,
                'security_analyst': RoleType.SECURITY_ANALYST,
                'technical_support': RoleType.TECHNICAL_SUPPORT,
                'penetration_tester': RoleType.PENETRATION_TESTER,
                'system_admin': RoleType.SYSTEM_ADMIN
            }
            
            role_enum = role_mapping.get(new_role)
            if not role_enum:
                return {'success': False, 'error': f'Invalid role: {new_role}'}
            
            # Switch role
            success = self.prompt_layer.switch_role(session_id, role_enum)
            
            if success and session_id in self.active_sessions:
                self.active_sessions[session_id]['role_type'] = new_role
                self.active_sessions[session_id]['last_activity'] = time.time()
            
            return {
                'success': success,
                'new_role': new_role if success else None
            }
            
        except Exception as e:
            logger.error(f"Role switch error: {e}")
            return {'success': False, 'error': str(e)}
    
    async def handle_end_session(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle session termination"""
        try:
            session_id = data.get('session_id')
            
            if not session_id:
                return {'success': False, 'error': 'Session ID required'}
            
            # End session in prompt layer
            success = self.prompt_layer.end_session(session_id)
            
            # Remove from tracking
            if session_id in self.active_sessions:
                del self.active_sessions[session_id]
                self.metrics['active_sessions'] = len(self.active_sessions)
            
            return {'success': success}
            
        except Exception as e:
            logger.error(f"Session end error: {e}")
            return {'success': False, 'error': str(e)}
    
    async def handle_get_status(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle status request"""
        try:
            status = {
                'success': True,
                'server_status': 'running' if self.is_running else 'stopped',
                'ai_components': {
                    'transformer_loaded': self.transformer_model is not None,
                    'prompt_layer_active': self.prompt_layer is not None,
                    'tokenizer_ready': self.tokenizer is not None
                },
                'metrics': self.metrics.copy(),
                'active_connections': len(self.php_connections),
                'memory_usage': self._get_memory_usage(),
                'uptime': time.time() - getattr(self, 'start_time', time.time())
            }
            
            return status
            
        except Exception as e:
            logger.error(f"Status request error: {e}")
            return {'success': False, 'error': str(e)}
    
    async def handle_advanced_features(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle advanced features request"""
        try:
            user_id = data.get('user_id', 'default_user')
            message = data.get('message', '')
            feature_type = data.get('feature_type', 'process_message')
            
            if not message:
                return {'success': False, 'error': 'Empty message provided'}
            
            if feature_type == 'process_message':
                # Process message with advanced features
                result = self.advanced_features.process_message(user_id, message)
                return {
                    'success': True,
                    'advanced_features': result,
                    'feature_type': feature_type
                }
            elif feature_type == 'get_insights':
                # Get user insights
                insights = self.advanced_features.get_user_insights(user_id)
                return {
                    'success': True,
                    'insights': insights,
                    'feature_type': feature_type
                }
            else:
                return {
                    'success': False,
                    'error': f'Unknown feature type: {feature_type}'
                }
                
        except Exception as e:
            logger.error(f"Error handling advanced features request: {e}")
            return {'success': False, 'error': str(e)}
    
    async def send_error_response(self, websocket, error_message: str):
        """Send error response to PHP client"""
        response = {
            'success': False,
            'error': error_message,
            'timestamp': time.time()
        }
        try:
            await websocket.send(json.dumps(response))
        except Exception as e:
            logger.error(f"Failed to send error response: {e}")
    
    async def cleanup_sessions(self):
        """Background task to cleanup expired sessions"""
        while self.is_running:
            try:
                current_time = time.time()
                session_timeout = self.config.get('session_timeout', 3600)  # 1 hour
                
                expired_sessions = []
                for session_id, session_data in self.active_sessions.items():
                    if current_time - session_data['last_activity'] > session_timeout:
                        expired_sessions.append(session_id)
                
                for session_id in expired_sessions:
                    logger.info(f"Cleaning up expired session: {session_id}")
                    self.prompt_layer.end_session(session_id)
                    del self.active_sessions[session_id]
                
                if expired_sessions:
                    self.metrics['active_sessions'] = len(self.active_sessions)
                
                await asyncio.sleep(300)  # Check every 5 minutes
                
            except Exception as e:
                logger.error(f"Session cleanup error: {e}")
                await asyncio.sleep(60)
    
    async def log_metrics(self):
        """Background task to log performance metrics"""
        while self.is_running:
            try:
                avg_processing_time = 0
                if self.metrics['requests_processed'] > 0:
                    avg_processing_time = (
                        self.metrics['total_inference_time'] / 
                        self.metrics['requests_processed']
                    )
                
                logger.info(
                    f"Metrics - Requests: {self.metrics['requests_processed']}, "
                    f"Avg Processing Time: {avg_processing_time:.3f}s, "
                    f"Active Sessions: {self.metrics['active_sessions']}, "
                    f"Errors: {self.metrics['errors']}"
                )
                
                await asyncio.sleep(300)  # Log every 5 minutes
                
            except Exception as e:
                logger.error(f"Metrics logging error: {e}")
                await asyncio.sleep(60)
    
    def _get_memory_usage(self) -> Dict[str, float]:
        """Get current memory usage statistics"""
        try:
            import psutil
            process = psutil.Process()
            memory_info = process.memory_info()
            
            return {
                'rss_mb': memory_info.rss / 1024 / 1024,
                'vms_mb': memory_info.vms / 1024 / 1024,
                'percent': process.memory_percent()
            }
        except ImportError:
            return {'error': 'psutil not available'}
        except Exception as e:
            return {'error': str(e)}
    
    def stop(self):
        """Stop the bridge server"""
        self.is_running = False
        logger.info("Chat AI Bridge stopping...")

def load_config(config_file: str = 'config/chat_ai_bridge.json') -> Dict[str, Any]:
    """Load configuration from file"""
    default_config = {
        'host': 'localhost',
        'port': 8765,
        'vocab_size': 10000,
        'session_timeout': 3600,
        'transformer': {
            'd_model': 512,
            'n_heads': 8,
            'n_layers': 6,
            'd_ff': 2048,
            'max_len': 1024,
            'dropout': 0.1
        }
    }
    
    try:
        with open(config_file, 'r') as f:
            user_config = json.load(f)
            default_config.update(user_config)
    except FileNotFoundError:
        logger.warning(f"Config file {config_file} not found, using defaults")
    except Exception as e:
        logger.error(f"Error loading config: {e}")
    
    return default_config

async def main():
    """Main entry point"""
    # Set up uvloop for better performance
    asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())
    
    # Load configuration
    config = load_config()
    
    # Create and start bridge
    bridge = ChatAIBridge(config)
    bridge.start_time = time.time()
    
    try:
        await bridge.start_server()
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
    except Exception as e:
        logger.error(f"Server error: {e}")
    finally:
        bridge.stop()

if __name__ == "__main__":
    # Ensure required directories exist
    import os
    os.makedirs('logs', exist_ok=True)
    os.makedirs('config', exist_ok=True)
    
    # Run the bridge
    asyncio.run(main()) 