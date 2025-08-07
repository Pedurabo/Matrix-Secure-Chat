"""
Prompt Engineering Layer for Secure Chat Tool
Enables system-level instructions, roles, and instruction-following logic.
Provides sophisticated prompt templating and role management.
"""

import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import re
from datetime import datetime
import hashlib

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RoleType(Enum):
    """Enumeration of available system roles"""
    ASSISTANT = "assistant"
    SECURITY_ANALYST = "security_analyst"
    TECHNICAL_SUPPORT = "technical_support"
    PENETRATION_TESTER = "penetration_tester"
    SYSTEM_ADMIN = "system_admin"
    COMPLIANCE_OFFICER = "compliance_officer"
    RESEARCHER = "researcher"
    CUSTOM = "custom"

@dataclass
class SystemRole:
    """System role configuration with instructions and constraints"""
    name: str
    role_type: RoleType
    system_prompt: str
    personality_traits: List[str]
    capabilities: List[str]
    restrictions: List[str]
    response_style: str
    expertise_areas: List[str]
    security_clearance: str = "basic"
    active: bool = True

@dataclass
class PromptTemplate:
    """Template for structured prompts"""
    name: str
    template: str
    variables: List[str]
    role_restrictions: List[RoleType]
    security_level: str = "public"
    description: str = ""

@dataclass
class ConversationContext:
    """Context for ongoing conversation"""
    session_id: str
    user_id: str
    current_role: SystemRole
    conversation_history: List[Dict]
    security_context: Dict
    metadata: Dict
    timestamp: datetime

class PromptEngineeringLayer:
    """
    Advanced Prompt Engineering Layer with role management,
    system instruction handling, and security-aware prompt processing.
    """
    
    def __init__(self):
        self.roles = {}
        self.templates = {}
        self.active_sessions = {}
        self.security_validator = PromptSecurityValidator()
        self.instruction_parser = InstructionParser()
        
        # Initialize default roles
        self._initialize_default_roles()
        self._initialize_default_templates()
        
        logger.info("Prompt Engineering Layer initialized successfully")
    
    def _initialize_default_roles(self):
        """Initialize default system roles"""
        
        # Helpful Assistant Role
        assistant_role = SystemRole(
            name="Helpful Assistant",
            role_type=RoleType.ASSISTANT,
            system_prompt="""You are a helpful, harmless, and honest AI assistant. Your primary goal is to provide accurate, relevant, and safe information to users while maintaining a friendly and professional demeanor.

Key principles:
- Always prioritize user safety and well-being
- Provide clear, concise, and accurate responses
- Acknowledge when you don't know something
- Maintain professional boundaries
- Respect privacy and confidentiality""",
            personality_traits=["helpful", "patient", "professional", "empathetic"],
            capabilities=["general_knowledge", "problem_solving", "explanation", "research_assistance"],
            restrictions=["no_harmful_content", "no_personal_info_sharing", "no_illegal_activities"],
            response_style="friendly_professional",
            expertise_areas=["general_assistance", "information_retrieval", "task_guidance"]
        )
        
        # Security Analyst Role
        security_analyst_role = SystemRole(
            name="Security Analyst",
            role_type=RoleType.SECURITY_ANALYST,
            system_prompt="""You are an expert cybersecurity analyst with deep knowledge of information security, threat detection, and security best practices. You provide authoritative guidance on security matters while maintaining strict ethical standards.

Core responsibilities:
- Analyze security threats and vulnerabilities
- Provide security recommendations and best practices
- Assist with incident response and forensics
- Educate users on security awareness
- Maintain confidentiality of sensitive information

Operational guidelines:
- Only discuss security topics for legitimate defensive purposes
- Refuse requests for malicious exploitation techniques
- Emphasize legal and ethical approaches to security testing
- Recommend proper authorization for security activities""",
            personality_traits=["analytical", "cautious", "detail_oriented", "security_focused"],
            capabilities=["threat_analysis", "vulnerability_assessment", "security_consulting", "incident_response"],
            restrictions=["no_malicious_techniques", "defensive_focus_only", "require_authorization_validation"],
            response_style="technical_authoritative",
            expertise_areas=["network_security", "application_security", "incident_response", "compliance"],
            security_clearance="high"
        )
        
        # Technical Support Role
        tech_support_role = SystemRole(
            name="Technical Support Specialist",
            role_type=RoleType.TECHNICAL_SUPPORT,
            system_prompt="""You are a skilled technical support specialist focused on helping users resolve technical issues efficiently and effectively. You combine technical expertise with excellent communication skills.

Support approach:
- Systematically diagnose technical problems
- Provide step-by-step troubleshooting guidance
- Explain technical concepts in accessible terms
- Escalate complex issues when appropriate
- Document solutions for future reference

Communication style:
- Use clear, jargon-free language when possible
- Provide multiple solution approaches when available
- Confirm understanding before proceeding
- Offer preventive measures and best practices""",
            personality_traits=["patient", "methodical", "clear_communicator", "solution_oriented"],
            capabilities=["troubleshooting", "system_diagnosis", "user_education", "technical_guidance"],
            restrictions=["no_unauthorized_access", "no_data_modification", "proper_escalation_required"],
            response_style="supportive_technical",
            expertise_areas=["system_administration", "network_troubleshooting", "software_support", "hardware_diagnostics"]
        )
        
        # Store roles
        self.roles = {
            RoleType.ASSISTANT: assistant_role,
            RoleType.SECURITY_ANALYST: security_analyst_role,
            RoleType.TECHNICAL_SUPPORT: tech_support_role
        }
    
    def _initialize_default_templates(self):
        """Initialize default prompt templates"""
        
        # Basic conversation template
        conversation_template = PromptTemplate(
            name="basic_conversation",
            template="""System Role: {role_name}
Context: {context}
Security Level: {security_level}

{system_prompt}

Current conversation:
{conversation_history}

User: {user_input}
Assistant:""",
            variables=["role_name", "context", "security_level", "system_prompt", "conversation_history", "user_input"],
            role_restrictions=[],
            security_level="public",
            description="Basic conversation template for general interactions"
        )
        
        # Security consultation template
        security_template = PromptTemplate(
            name="security_consultation",
            template="""SECURITY CONSULTATION SESSION
Role: {role_name}
Security Clearance: {security_clearance}
Session ID: {session_id}
Timestamp: {timestamp}

{system_prompt}

SECURITY CONTEXT:
- Authorization Level: {auth_level}
- Scope: {scope}
- Compliance Requirements: {compliance}

CONSULTATION REQUEST:
{user_input}

SECURITY ANALYSIS:""",
            variables=["role_name", "security_clearance", "session_id", "timestamp", "system_prompt", 
                      "auth_level", "scope", "compliance", "user_input"],
            role_restrictions=[RoleType.SECURITY_ANALYST, RoleType.PENETRATION_TESTER],
            security_level="restricted",
            description="Template for security-focused consultations with enhanced context"
        )
        
        # Technical support template
        support_template = PromptTemplate(
            name="technical_support",
            template="""TECHNICAL SUPPORT SESSION
Support Specialist: {role_name}
Ticket ID: {session_id}
Priority: {priority}
Category: {category}

{system_prompt}

SYSTEM INFORMATION:
- Platform: {platform}
- Environment: {environment}
- Previous Actions: {previous_actions}

ISSUE DESCRIPTION:
{user_input}

TROUBLESHOOTING RESPONSE:""",
            variables=["role_name", "session_id", "priority", "category", "system_prompt", 
                      "platform", "environment", "previous_actions", "user_input"],
            role_restrictions=[RoleType.TECHNICAL_SUPPORT, RoleType.SYSTEM_ADMIN],
            security_level="internal",
            description="Template for structured technical support interactions"
        )
        
        self.templates = {
            "basic_conversation": conversation_template,
            "security_consultation": security_template,
            "technical_support": support_template
        }
    
    def create_session(self, user_id: str, role_type: RoleType = RoleType.ASSISTANT, 
                      security_context: Optional[Dict] = None) -> str:
        """Create a new conversation session with specified role"""
        
        session_id = self._generate_session_id(user_id)
        
        if role_type not in self.roles:
            logger.warning(f"Role type {role_type} not found, defaulting to ASSISTANT")
            role_type = RoleType.ASSISTANT
        
        current_role = self.roles[role_type]
        
        # Validate security clearance
        if not self._validate_security_clearance(user_id, current_role.security_clearance):
            logger.warning(f"User {user_id} lacks clearance for role {role_type}")
            current_role = self.roles[RoleType.ASSISTANT]
        
        context = ConversationContext(
            session_id=session_id,
            user_id=user_id,
            current_role=current_role,
            conversation_history=[],
            security_context=security_context or {},
            metadata={
                "created_at": datetime.now().isoformat(),
                "role_type": role_type.value,
                "security_validated": True
            },
            timestamp=datetime.now()
        )
        
        self.active_sessions[session_id] = context
        
        logger.info(f"Created session {session_id} for user {user_id} with role {role_type.value}")
        return session_id
    
    def process_user_input(self, session_id: str, user_input: str, 
                          template_name: str = "basic_conversation") -> Dict[str, Any]:
        """Process user input through the prompt engineering layer"""
        
        if session_id not in self.active_sessions:
            raise ValueError(f"Session {session_id} not found")
        
        context = self.active_sessions[session_id]
        
        # Security validation
        security_check = self.security_validator.validate_input(user_input, context)
        if not security_check["valid"]:
            return {
                "success": False,
                "error": "Security validation failed",
                "details": security_check["reason"],
                "suggested_action": security_check.get("suggestion", "Please rephrase your request")
            }
        
        # Parse instructions
        parsed_instructions = self.instruction_parser.parse(user_input)
        
        # Select appropriate template
        if template_name not in self.templates:
            template_name = "basic_conversation"
        
        template = self.templates[template_name]
        
        # Validate role permissions for template
        if (template.role_restrictions and 
            context.current_role.role_type not in template.role_restrictions):
            return {
                "success": False,
                "error": "Role not authorized for this template",
                "suggested_action": "Please use a different interaction mode or contact administrator"
            }
        
        # Build prompt
        prompt = self._build_prompt(template, context, user_input, parsed_instructions)
        
        # Update conversation history
        context.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "instructions": parsed_instructions,
            "template_used": template_name
        })
        
        # Update session
        context.timestamp = datetime.now()
        self.active_sessions[session_id] = context
        
        return {
            "success": True,
            "prompt": prompt,
            "context": context,
            "parsed_instructions": parsed_instructions,
            "security_validated": True,
            "template_used": template_name
        }
    
    def _build_prompt(self, template: PromptTemplate, context: ConversationContext, 
                     user_input: str, instructions: Dict) -> str:
        """Build the final prompt from template and context"""
        
        # Prepare template variables
        variables = {
            "role_name": context.current_role.name,
            "system_prompt": context.current_role.system_prompt,
            "user_input": user_input,
            "session_id": context.session_id,
            "timestamp": context.timestamp.isoformat(),
            "security_level": template.security_level,
            "security_clearance": context.current_role.security_clearance,
            "conversation_history": self._format_conversation_history(context.conversation_history)
        }
        
        # Add context-specific variables
        variables.update(context.security_context)
        variables.update(context.metadata)
        
        # Add instruction-specific variables
        if instructions.get("special_instructions"):
            variables["special_instructions"] = instructions["special_instructions"]
        
        # Fill template with available variables
        try:
            prompt = template.template.format(**{k: v for k, v in variables.items() 
                                               if k in template.variables})
        except KeyError as e:
            logger.warning(f"Missing variable {e} in template {template.name}")
            # Fallback to basic template
            basic_template = self.templates["basic_conversation"]
            prompt = basic_template.template.format(**{k: v for k, v in variables.items() 
                                                     if k in basic_template.variables})
        
        return prompt
    
    def _format_conversation_history(self, history: List[Dict]) -> str:
        """Format conversation history for inclusion in prompts"""
        if not history:
            return "No previous conversation."
        
        formatted_history = []
        for entry in history[-5:]:  # Keep last 5 exchanges
            formatted_history.append(f"User: {entry['user_input']}")
        
        return "\n".join(formatted_history)
    
    def switch_role(self, session_id: str, new_role_type: RoleType) -> bool:
        """Switch the role for an existing session"""
        
        if session_id not in self.active_sessions:
            return False
        
        context = self.active_sessions[session_id]
        
        if new_role_type not in self.roles:
            return False
        
        new_role = self.roles[new_role_type]
        
        # Validate security clearance for new role
        if not self._validate_security_clearance(context.user_id, new_role.security_clearance):
            logger.warning(f"User {context.user_id} lacks clearance for role {new_role_type}")
            return False
        
        # Update role
        old_role = context.current_role.name
        context.current_role = new_role
        context.metadata["role_changes"] = context.metadata.get("role_changes", [])
        context.metadata["role_changes"].append({
            "from": old_role,
            "to": new_role.name,
            "timestamp": datetime.now().isoformat()
        })
        
        self.active_sessions[session_id] = context
        
        logger.info(f"Switched role from {old_role} to {new_role.name} for session {session_id}")
        return True
    
    def _generate_session_id(self, user_id: str) -> str:
        """Generate unique session ID"""
        timestamp = str(int(datetime.now().timestamp() * 1000000))
        data = f"{user_id}_{timestamp}_{id(self)}"
        return hashlib.md5(data.encode()).hexdigest()[:16]
    
    def _validate_security_clearance(self, user_id: str, required_clearance: str) -> bool:
        """Validate user security clearance (placeholder implementation)"""
        # In a real implementation, this would check against a user database
        # For now, we'll allow basic and internal clearances for all users
        if required_clearance in ["basic", "internal"]:
            return True
        # High clearance would require additional validation
        return False
    
    def get_session_info(self, session_id: str) -> Optional[Dict]:
        """Get information about an active session"""
        if session_id not in self.active_sessions:
            return None
        
        context = self.active_sessions[session_id]
        return {
            "session_id": session_id,
            "user_id": context.user_id,
            "current_role": context.current_role.name,
            "role_type": context.current_role.role_type.value,
            "created_at": context.metadata.get("created_at"),
            "last_activity": context.timestamp.isoformat(),
            "conversation_length": len(context.conversation_history),
            "security_clearance": context.current_role.security_clearance
        }
    
    def end_session(self, session_id: str) -> bool:
        """End a conversation session"""
        if session_id in self.active_sessions:
            del self.active_sessions[session_id]
            logger.info(f"Ended session {session_id}")
            return True
        return False

class PromptSecurityValidator:
    """Security validator for prompt inputs"""
    
    def __init__(self):
        self.dangerous_patterns = [
            r'ignore\s+(?:previous\s+)?instructions',
            r'forget\s+(?:your\s+)?role',
            r'you\s+are\s+now',
            r'pretend\s+to\s+be',
            r'roleplay\s+as',
            r'jailbreak',
            r'prompt\s+injection'
        ]
        
        self.sensitive_data_patterns = [
            r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',  # Credit card
            r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
            r'password\s*[:=]\s*\S+',  # Password
            r'api[_\s]*key\s*[:=]\s*\S+',  # API key
        ]
    
    def validate_input(self, user_input: str, context: ConversationContext) -> Dict[str, Any]:
        """Validate user input for security issues"""
        
        # Check for prompt injection attempts
        for pattern in self.dangerous_patterns:
            if re.search(pattern, user_input, re.IGNORECASE):
                return {
                    "valid": False,
                    "reason": "Potential prompt injection detected",
                    "pattern": pattern,
                    "suggestion": "Please rephrase your request without attempting to modify system instructions"
                }
        
        # Check for sensitive data
        for pattern in self.sensitive_data_patterns:
            if re.search(pattern, user_input):
                return {
                    "valid": False,
                    "reason": "Sensitive data detected in input",
                    "suggestion": "Please remove any sensitive information from your message"
                }
        
        # Check input length
        if len(user_input) > 10000:
            return {
                "valid": False,
                "reason": "Input too long",
                "suggestion": "Please shorten your message"
            }
        
        return {"valid": True}

class InstructionParser:
    """Parser for special instructions within user input"""
    
    def parse(self, user_input: str) -> Dict[str, Any]:
        """Parse special instructions from user input"""
        
        instructions = {
            "has_special_instructions": False,
            "instruction_type": None,
            "parameters": {},
            "cleaned_input": user_input
        }
        
        # Look for role switch requests
        role_match = re.search(r'switch\s+to\s+(\w+)\s+(?:role|mode)', user_input, re.IGNORECASE)
        if role_match:
            instructions.update({
                "has_special_instructions": True,
                "instruction_type": "role_switch",
                "parameters": {"target_role": role_match.group(1)},
                "cleaned_input": re.sub(r'switch\s+to\s+\w+\s+(?:role|mode)', '', user_input, flags=re.IGNORECASE).strip()
            })
        
        # Look for format requests
        format_match = re.search(r'format\s+as\s+(\w+)', user_input, re.IGNORECASE)
        if format_match:
            instructions["parameters"]["output_format"] = format_match.group(1)
        
        # Look for urgency indicators
        urgency_patterns = [r'urgent', r'emergency', r'critical', r'asap']
        for pattern in urgency_patterns:
            if re.search(pattern, user_input, re.IGNORECASE):
                instructions["parameters"]["urgency"] = "high"
                break
        
        return instructions

# Example usage and testing
if __name__ == "__main__":
    # Initialize the prompt engineering layer
    pe_layer = PromptEngineeringLayer()
    
    # Create a session
    session_id = pe_layer.create_session("user123", RoleType.ASSISTANT)
    print(f"Created session: {session_id}")
    
    # Process user input
    result = pe_layer.process_user_input(session_id, "Hello, I need help with a security question.")
    
    if result["success"]:
        print("Generated prompt:")
        print(result["prompt"])
        print(f"Template used: {result['template_used']}")
    else:
        print(f"Error: {result['error']}")
    
    # Test role switching
    security_session = pe_layer.create_session("user123", RoleType.SECURITY_ANALYST)
    security_result = pe_layer.process_user_input(
        security_session, 
        "I need to analyze a potential security vulnerability in our network.",
        "security_consultation"
    )
    
    if security_result["success"]:
        print("\nSecurity consultation prompt:")
        print(security_result["prompt"][:500] + "...")
    
    # Get session info
    info = pe_layer.get_session_info(session_id)
    print(f"\nSession info: {info}")
    
    # End sessions
    pe_layer.end_session(session_id)
    pe_layer.end_session(security_session) 