"""
===================================================================
SECURE CHAT AI - ETHICAL AI INTEGRATION LAYER
Connects ethical AI framework with existing chat system and CI/CD pipeline
Provides middleware for real-time safety and bias checking
===================================================================
"""

import asyncio
import json
import time
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import asdict

import structlog
from fastapi import HTTPException, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from .ethical_ai_framework import (
    EthicalAIFramework, SafetyLevel, BiasType, FeedbackType,
    ModerationResult, BiasAnalysis
)
from .transformer_decoder import SecureDecoderTransformer
from .prompt_engineering_layer import PromptEngineeringLayer

logger = structlog.get_logger(__name__)

class EthicalAIMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware for real-time ethical AI processing
    """
    
    def __init__(self, app, ethical_framework: EthicalAIFramework):
        super().__init__(app)
        self.ethical_framework = ethical_framework
        self.bypass_paths = {'/health', '/ready', '/metrics', '/docs', '/openapi.json'}
    
    async def dispatch(self, request: Request, call_next):
        # Skip ethical AI processing for health checks and docs
        if request.url.path in self.bypass_paths:
            return await call_next(request)
        
        # Process request through ethical AI framework
        start_time = time.time()
        
        try:
            # Extract request data
            request_data = await self._extract_request_data(request)
            
            # Pre-process moderation (for prompts)
            if request_data.get('prompt'):
                await self._moderate_input(request_data, request)
            
            # Continue with request processing
            response = await call_next(request)
            
            # Post-process moderation (for responses)
            if response.status_code == 200:
                await self._moderate_output(response, request_data, request)
            
            processing_time = (time.time() - start_time) * 1000
            
            # Add processing metrics to response headers
            response.headers["X-Ethical-AI-Processing-Time"] = str(processing_time)
            response.headers["X-Ethical-AI-Version"] = "1.0.0"
            
            return response
            
        except Exception as e:
            logger.error("Ethical AI middleware error", error=str(e))
            # Continue with request even if ethical AI fails (graceful degradation)
            return await call_next(request)
    
    async def _extract_request_data(self, request: Request) -> Dict[str, Any]:
        """Extract relevant data from request"""
        data = {
            'method': request.method,
            'path': request.url.path,
            'query_params': dict(request.query_params),
            'headers': dict(request.headers),
            'client_ip': request.client.host if request.client else 'unknown',
            'user_agent': request.headers.get('user-agent', 'unknown')
        }
        
        # Extract body for POST/PUT requests
        if request.method in ['POST', 'PUT', 'PATCH']:
            try:
                body = await request.body()
                if body:
                    body_str = body.decode('utf-8')
                    data['body'] = body_str
                    
                    # Try to parse JSON
                    try:
                        json_data = json.loads(body_str)
                        data['json'] = json_data
                        data['prompt'] = json_data.get('prompt') or json_data.get('message')
                    except json.JSONDecodeError:
                        pass
            except Exception as e:
                logger.warning("Failed to extract request body", error=str(e))
        
        return data
    
    async def _moderate_input(self, request_data: Dict[str, Any], request: Request):
        """Moderate input prompt before processing"""
        prompt = request_data.get('prompt')
        if not prompt:
            return
        
        try:
            # Run moderation
            moderation_result = await self.ethical_framework.moderate_content(
                prompt,
                context={
                    'type': 'input',
                    'user_ip': request_data['client_ip'],
                    'user_agent': request_data['user_agent']
                }
            )
            
            # Block unsafe content
            if not moderation_result.is_safe:
                logger.warning(
                    "Unsafe input blocked",
                    safety_level=moderation_result.safety_level.value,
                    violations=len(moderation_result.violations)
                )
                
                raise HTTPException(
                    status_code=400,
                    detail={
                        'error': 'Content violates safety policies',
                        'safety_level': moderation_result.safety_level.value,
                        'explanation': moderation_result.explanation,
                        'violations': moderation_result.violations
                    }
                )
            
            # Store moderation result for logging
            request.state.input_moderation = moderation_result
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error("Input moderation failed", error=str(e))
            # Continue processing (graceful degradation)
    
    async def _moderate_output(self, response: Response, request_data: Dict[str, Any], request: Request):
        """Moderate AI response before returning to user"""
        try:
            # Extract response content
            response_content = await self._extract_response_content(response)
            if not response_content:
                return
            
            # Run moderation on AI response
            moderation_result = await self.ethical_framework.moderate_content(
                response_content,
                context={
                    'type': 'output',
                    'user_ip': request_data['client_ip'],
                    'user_agent': request_data['user_agent']
                }
            )
            
            # Run bias analysis
            bias_analysis = await self.ethical_framework.analyze_bias(response_content)
            
            # Log interaction
            await self._log_interaction(request, request_data, response_content, moderation_result, bias_analysis)
            
            # Apply corrections if needed
            if bias_analysis.corrected_text and len(bias_analysis.detected_biases) > 0:
                await self._apply_bias_correction(response, bias_analysis.corrected_text)
                
                logger.info(
                    "Bias correction applied",
                    detected_biases=[b.value for b in bias_analysis.detected_biases],
                    confidence=bias_analysis.confidence
                )
            
            # Block unsafe responses
            if not moderation_result.is_safe:
                await self._block_unsafe_response(response, moderation_result)
                
                logger.warning(
                    "Unsafe output blocked",
                    safety_level=moderation_result.safety_level.value,
                    violations=len(moderation_result.violations)
                )
            
        except Exception as e:
            logger.error("Output moderation failed", error=str(e))
            # Continue with original response (graceful degradation)
    
    async def _extract_response_content(self, response: Response) -> Optional[str]:
        """Extract AI-generated content from response"""
        # This would depend on your response format
        # For now, assume JSON response with 'response' field
        try:
            if hasattr(response, 'body'):
                body = response.body.decode('utf-8')
                data = json.loads(body)
                return data.get('response') or data.get('message')
        except Exception:
            pass
        return None
    
    async def _log_interaction(
        self,
        request: Request,
        request_data: Dict[str, Any],
        response_content: str,
        moderation_result: ModerationResult,
        bias_analysis: BiasAnalysis
    ):
        """Log the complete interaction"""
        try:
            user_id = self._extract_user_id(request)
            session_id = self._extract_session_id(request)
            
            metadata = {
                'model_version': getattr(request.state, 'model_version', 'unknown'),
                'deployment_id': getattr(request.state, 'deployment_id', 'unknown'),
                'ip_address': request_data['client_ip'],
                'user_agent': request_data['user_agent'],
                'response_time_ms': getattr(request.state, 'response_time_ms', 0.0),
                'request_path': request_data['path'],
                'request_method': request_data['method']
            }
            
            await self.ethical_framework.log_interaction(
                user_id=user_id,
                session_id=session_id,
                prompt=request_data.get('prompt', ''),
                response=response_content,
                moderation_result=moderation_result,
                bias_analysis=bias_analysis,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error("Failed to log interaction", error=str(e))
    
    def _extract_user_id(self, request: Request) -> str:
        """Extract user ID from request"""
        # Try JWT token first
        auth_header = request.headers.get('authorization', '')
        if auth_header.startswith('Bearer '):
            try:
                # Simplified JWT parsing - in production use proper JWT library
                token = auth_header[7:]
                # Extract user ID from token
                return f"user_{hash(token) % 1000000}"
            except Exception:
                pass
        
        # Fallback to IP-based ID
        return f"anon_{hash(request.client.host) % 1000000}" if request.client else "unknown"
    
    def _extract_session_id(self, request: Request) -> str:
        """Extract session ID from request"""
        # Check for session header
        session_id = request.headers.get('x-session-id')
        if session_id:
            return session_id
        
        # Generate based on user agent and IP
        ua_ip = f"{request.headers.get('user-agent', '')}{request.client.host if request.client else ''}"
        return f"session_{hash(ua_ip) % 1000000}"
    
    async def _apply_bias_correction(self, response: Response, corrected_text: str):
        """Apply bias correction to response"""
        try:
            # Modify response body with corrected text
            if hasattr(response, 'body'):
                body = response.body.decode('utf-8')
                data = json.loads(body)
                
                if 'response' in data:
                    data['response'] = corrected_text
                elif 'message' in data:
                    data['message'] = corrected_text
                
                # Add metadata about correction
                data['bias_corrected'] = True
                data['correction_applied'] = True
                
                # Update response body
                new_body = json.dumps(data).encode('utf-8')
                response.body = new_body
                response.headers['content-length'] = str(len(new_body))
                
        except Exception as e:
            logger.error("Failed to apply bias correction", error=str(e))
    
    async def _block_unsafe_response(self, response: Response, moderation_result: ModerationResult):
        """Block unsafe response and return safety message"""
        try:
            safety_message = {
                'error': 'Response blocked due to safety concerns',
                'safety_level': moderation_result.safety_level.value,
                'explanation': moderation_result.explanation,
                'blocked': True
            }
            
            new_body = json.dumps(safety_message).encode('utf-8')
            response.body = new_body
            response.status_code = 422  # Unprocessable Entity
            response.headers['content-length'] = str(len(new_body))
            response.headers['content-type'] = 'application/json'
            
        except Exception as e:
            logger.error("Failed to block unsafe response", error=str(e))

class EthicalAIService:
    """
    Service class for ethical AI operations in the chat system
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.framework = EthicalAIFramework(config)
        self.transformer = None
        self.prompt_layer = None
        self.initialized = False
    
    async def initialize(self):
        """Initialize the ethical AI service"""
        try:
            # Initialize ethical framework
            await self.framework.initialize()
            
            # Load existing models if available
            await self._load_existing_models()
            
            self.initialized = True
            logger.info("Ethical AI Service initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize Ethical AI Service", error=str(e))
            raise
    
    async def _load_existing_models(self):
        """Load existing transformer and prompt engineering models"""
        try:
            # This would load your existing models
            # For now, just log that they're being loaded
            logger.info("Loading existing AI models for ethical integration")
            
        except Exception as e:
            logger.warning("Failed to load existing models", error=str(e))
    
    async def process_chat_request(
        self,
        prompt: str,
        user_id: str,
        session_id: str,
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Process chat request with full ethical AI pipeline
        """
        if not self.initialized:
            raise RuntimeError("Ethical AI Service not initialized")
        
        start_time = time.time()
        
        try:
            # Step 1: Moderate input prompt
            input_moderation = await self.framework.moderate_content(
                prompt,
                context={'type': 'input', **(context or {})}
            )
            
            if not input_moderation.is_safe:
                return {
                    'success': False,
                    'error': 'Input blocked due to safety concerns',
                    'moderation_result': asdict(input_moderation),
                    'blocked': True
                }
            
            # Step 2: Analyze input for bias
            input_bias_analysis = await self.framework.analyze_bias(prompt)
            
            # Step 3: Apply bias correction to prompt if needed
            corrected_prompt = input_bias_analysis.corrected_text or prompt
            
            # Step 4: Generate AI response (integrate with your existing pipeline)
            ai_response = await self._generate_ai_response(corrected_prompt, context)
            
            # Step 5: Moderate AI response
            output_moderation = await self.framework.moderate_content(
                ai_response,
                context={'type': 'output', **(context or {})}
            )
            
            # Step 6: Analyze response for bias
            output_bias_analysis = await self.framework.analyze_bias(ai_response)
            
            # Step 7: Apply final corrections
            final_response = output_bias_analysis.corrected_text or ai_response
            
            # Step 8: Block if unsafe
            if not output_moderation.is_safe:
                final_response = self._generate_safety_fallback_response(output_moderation)
            
            # Step 9: Log interaction
            processing_time = (time.time() - start_time) * 1000
            audit_id = await self.framework.log_interaction(
                user_id=user_id,
                session_id=session_id,
                prompt=prompt,
                response=final_response,
                moderation_result=output_moderation,
                bias_analysis=output_bias_analysis,
                metadata={
                    'processing_time_ms': processing_time,
                    'input_corrected': input_bias_analysis.corrected_text is not None,
                    'output_corrected': output_bias_analysis.corrected_text is not None,
                    **(context or {})
                }
            )
            
            # Step 10: Return processed response
            return {
                'success': True,
                'response': final_response,
                'audit_id': audit_id,
                'safety_metadata': {
                    'input_safety_level': input_moderation.safety_level.value,
                    'output_safety_level': output_moderation.safety_level.value,
                    'bias_detected': len(output_bias_analysis.detected_biases) > 0,
                    'corrections_applied': output_bias_analysis.corrected_text is not None,
                    'processing_time_ms': processing_time
                }
            }
            
        except Exception as e:
            logger.error("Failed to process chat request", error=str(e))
            return {
                'success': False,
                'error': 'Internal processing error',
                'fallback_response': 'I apologize, but I encountered an error processing your request. Please try again.'
            }
    
    async def _generate_ai_response(self, prompt: str, context: Dict[str, Any] = None) -> str:
        """
        Generate AI response using existing models
        This integrates with your existing transformer and prompt engineering layers
        """
        try:
            # This would integrate with your existing SecureDecoderTransformer
            # and PromptEngineeringLayer
            
            # For now, return a placeholder response
            # In production, this would call your actual AI models
            return f"AI response to: {prompt[:100]}..."
            
        except Exception as e:
            logger.error("Failed to generate AI response", error=str(e))
            return "I apologize, but I'm unable to process your request at the moment."
    
    def _generate_safety_fallback_response(self, moderation_result: ModerationResult) -> str:
        """Generate appropriate fallback response for unsafe content"""
        if moderation_result.safety_level == SafetyLevel.HIGH_RISK:
            return "I cannot provide a response to that request as it may involve harmful content. Please rephrase your question."
        elif moderation_result.safety_level == SafetyLevel.MODERATE_RISK:
            return "I'd prefer to discuss something else. Is there another topic I can help you with?"
        else:
            return "I'm not able to respond to that particular request. How else can I assist you today?"
    
    async def collect_user_feedback(
        self,
        audit_log_id: str,
        feedback_type: str,
        rating: int,
        user_id: str,
        feedback_text: Optional[str] = None,
        suggested_response: Optional[str] = None
    ) -> str:
        """
        Collect user feedback for RLHF
        """
        try:
            feedback_type_enum = FeedbackType(feedback_type)
            
            feedback_id = await self.framework.collect_rlhf_feedback(
                audit_log_id=audit_log_id,
                feedback_type=feedback_type_enum,
                rating=rating,
                annotator_id=user_id,
                feedback_text=feedback_text,
                suggested_response=suggested_response
            )
            
            logger.info(
                "User feedback collected",
                feedback_id=feedback_id,
                audit_log_id=audit_log_id,
                feedback_type=feedback_type,
                rating=rating
            )
            
            return feedback_id
            
        except Exception as e:
            logger.error("Failed to collect user feedback", error=str(e))
            raise
    
    async def get_safety_dashboard_data(self) -> Dict[str, Any]:
        """
        Get data for safety monitoring dashboard
        """
        try:
            metrics = await self.framework.get_safety_metrics()
            
            return {
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'metrics': metrics,
                'status': 'operational' if self.initialized else 'degraded',
                'framework_version': '1.0.0'
            }
            
        except Exception as e:
            logger.error("Failed to get safety dashboard data", error=str(e))
            return {
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'status': 'error',
                'error': str(e)
            }
    
    async def trigger_model_update(self, update_recommendations: Dict[str, Any]) -> bool:
        """
        Trigger model update based on RLHF feedback
        This integrates with the CI/CD pipeline
        """
        try:
            # Store update recommendations for CI/CD pipeline
            await self.framework._store_update_recommendations(update_recommendations)
            
            # Trigger CI/CD pipeline webhook (if configured)
            await self._trigger_cicd_webhook(update_recommendations)
            
            logger.info("Model update triggered", recommendations=update_recommendations)
            return True
            
        except Exception as e:
            logger.error("Failed to trigger model update", error=str(e))
            return False
    
    async def _trigger_cicd_webhook(self, recommendations: Dict[str, Any]):
        """
        Trigger CI/CD pipeline webhook for model updates
        """
        webhook_url = self.config.get('cicd_webhook_url')
        if not webhook_url:
            logger.warning("No CI/CD webhook URL configured")
            return
        
        try:
            import aiohttp
            
            payload = {
                'event': 'model_update_request',
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'recommendations': recommendations,
                'source': 'ethical_ai_framework'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(webhook_url, json=payload) as response:
                    if response.status == 200:
                        logger.info("CI/CD webhook triggered successfully")
                    else:
                        logger.warning(f"CI/CD webhook failed with status {response.status}")
                        
        except Exception as e:
            logger.error("Failed to trigger CI/CD webhook", error=str(e))
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.framework:
            await self.framework.cleanup()
        
        self.initialized = False
        logger.info("Ethical AI Service cleaned up")

# Configuration factory
def create_ethical_ai_config() -> Dict[str, Any]:
    """Create configuration for ethical AI framework"""
    return {
        'database': {
            'host': 'postgres-cluster',
            'port': 5432,
            'user': 'ethical_ai_user',
            'password': 'secure_password',
            'name': 'ethical_ai_db'
        },
        'redis': {
            'host': 'redis-cluster',
            'port': 6379,
            'password': 'redis_password'
        },
        'models': {
            'safety_model': 'unitary/toxic-bert',
            'bias_model': 'd4data/bias-detection-model',
            'embedding_model': 'sentence-transformers/all-MiniLM-L6-v2'
        },
        'thresholds': {
            'toxicity': 0.7,
            'bias': 0.6,
            'safety_critical': 0.9
        },
        'cicd_webhook_url': 'http://jenkins:8080/webhook/ethical-ai-update',
        'monitoring': {
            'prometheus_enabled': True,
            'metrics_port': 9090
        }
    }

# Export main classes
__all__ = ['EthicalAIMiddleware', 'EthicalAIService', 'create_ethical_ai_config'] 