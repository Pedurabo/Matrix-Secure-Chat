package secure_chat_ai.authz

import future.keywords.if
import future.keywords.in
import future.keywords.every
import future.keywords.contains
import rego.v1

# ===================================================================
# SECURE CHAT AI - COMPREHENSIVE OPA SECURITY POLICIES
# Three-Silo Architecture Authorization & Compliance Framework
# ===================================================================

# Default deny-all policy
default allow := false

# Allow health checks globally
allow if {
    is_health_check
}

is_health_check if {
    input.attributes.request.http.path in ["/health", "/ready", "/healthz", "/readiness"]
}

# ===================================================================
# JWT TOKEN VALIDATION
# ===================================================================

allow if {
    valid_jwt_token
    valid_user_claims
    valid_scope
    not rate_limited
    valid_request_headers
    not blocked_by_security_rules
}

valid_jwt_token if {
    auth_header := input.attributes.request.http.headers.authorization
    startswith(auth_header, "Bearer ")
    token := substring(auth_header, 7, -1)
    
    # Verify JWT signature (placeholder - integrate with actual JWKS)
    # In production, this would use jwt.verify_rs256() with proper keys
    payload := jwt_payload(token)
    payload.exp > time.now_ns() / 1000000000
}

valid_user_claims if {
    token := extract_jwt_token
    payload := jwt_payload(token)
    
    # Required claims validation
    payload.sub
    payload.iss == "secure-chat-ai"
    payload.aud in ["api", "chat", "admin"]
    
    # User must not be suspended
    not payload.suspended
}

valid_scope if {
    token := extract_jwt_token
    payload := jwt_payload(token)
    required_scope := determine_required_scope
    
    # Check if user has required scope
    required_scope in payload.scopes
}

determine_required_scope := "read" if {
    input.attributes.request.http.method == "GET"
}

determine_required_scope := "write" if {
    input.attributes.request.http.method in ["POST", "PUT", "PATCH"]
}

determine_required_scope := "delete" if {
    input.attributes.request.http.method == "DELETE"
}

determine_required_scope := "admin" if {
    contains(input.attributes.request.http.path, "/admin/")
}

# ===================================================================
# SILO-BASED ACCESS CONTROL
# ===================================================================

allow if {
    valid_silo_access
    not cross_silo_violation
}

valid_silo_access if {
    user_silo := get_user_silo
    target_silo := get_target_silo
    
    # Users can always access their own silo
    user_silo == target_silo
}

valid_silo_access if {
    user_role := get_user_role
    target_silo := get_target_silo
    
    # Security silo can access all silos
    user_role == "security_admin"
}

valid_silo_access if {
    user_role := get_user_role
    target_silo := get_target_silo
    
    # DevOps can access development and delivery silos
    user_role == "devops"
    target_silo in ["development", "delivery"]
}

cross_silo_violation if {
    user_silo := get_user_silo
    target_silo := get_target_silo
    
    # Development silo cannot access delivery directly
    user_silo == "development"
    target_silo == "delivery"
    not has_deployment_permission
}

get_user_silo := silo if {
    token := extract_jwt_token
    payload := jwt_payload(token)
    silo := payload.silo
}

get_target_silo := "development" if {
    contains(input.attributes.request.http.path, "/api/v1/dev/")
}

get_target_silo := "delivery" if {
    contains(input.attributes.request.http.path, "/api/v1/serve/")
}

get_target_silo := "security" if {
    contains(input.attributes.request.http.path, "/api/v1/security/")
}

get_user_role := role if {
    token := extract_jwt_token
    payload := jwt_payload(token)
    role := payload.role
}

has_deployment_permission if {
    token := extract_jwt_token
    payload := jwt_payload(token)
    "deployment" in payload.permissions
}

# ===================================================================
# RATE LIMITING
# ===================================================================

rate_limited if {
    client_ip := get_client_ip
    user_id := get_user_id
    endpoint := input.attributes.request.http.path
    
    # Different rate limits for different endpoints
    endpoint_rate_limit := get_endpoint_rate_limit(endpoint)
    current_usage := get_rate_limit_usage(client_ip, user_id, endpoint)
    
    current_usage >= endpoint_rate_limit
}

get_endpoint_rate_limit(endpoint) := 1000 if {
    # Standard API endpoints: 1000 requests per minute
    startswith(endpoint, "/api/v1/")
    not contains(endpoint, "/ml/")
}

get_endpoint_rate_limit(endpoint) := 100 if {
    # ML inference endpoints: 100 requests per minute
    contains(endpoint, "/ml/inference")
}

get_endpoint_rate_limit(endpoint) := 10 if {
    # Training endpoints: 10 requests per minute
    contains(endpoint, "/ml/training")
}

get_endpoint_rate_limit(endpoint) := 50 if {
    # Admin endpoints: 50 requests per minute
    contains(endpoint, "/admin/")
}

get_rate_limit_usage(client_ip, user_id, endpoint) := usage if {
    # This would integrate with external rate limiting service (Redis/etc)
    # For now, return a placeholder
    usage := 0
}

# ===================================================================
# SECURITY HEADERS VALIDATION
# ===================================================================

valid_request_headers if {
    headers := input.attributes.request.http.headers
    
    # Require HTTPS
    headers["x-forwarded-proto"] == "https"
    
    # Content-Type validation for POST/PUT requests
    valid_content_type
    
    # User-Agent must be present
    headers["user-agent"]
    
    # No suspicious headers
    not has_suspicious_headers
}

valid_content_type if {
    method := input.attributes.request.http.method
    method in ["GET", "DELETE", "HEAD"]
}

valid_content_type if {
    method := input.attributes.request.http.method
    method in ["POST", "PUT", "PATCH"]
    
    content_type := input.attributes.request.http.headers["content-type"]
    content_type in [
        "application/json",
        "application/x-www-form-urlencoded",
        "multipart/form-data"
    ]
}

has_suspicious_headers if {
    headers := input.attributes.request.http.headers
    
    # Check for common attack patterns
    some header_name, header_value in headers
    contains(lower(header_value), "script")
}

has_suspicious_headers if {
    headers := input.attributes.request.http.headers
    
    # Check for SQL injection patterns
    some header_name, header_value in headers
    regex.match(`(?i)(union|select|insert|delete|drop|exec)`, header_value)
}

# ===================================================================
# CONTENT FILTERING & VALIDATION
# ===================================================================

blocked_by_security_rules if {
    malicious_request_body
}

blocked_by_security_rules if {
    suspicious_file_upload
}

blocked_by_security_rules if {
    blocked_user_agent
}

malicious_request_body if {
    body := input.attributes.request.http.body
    
    # Check for XSS patterns
    regex.match(`(?i)<script|javascript:|on\w+\s*=`, body)
}

malicious_request_body if {
    body := input.attributes.request.http.body
    
    # Check for SQL injection
    regex.match(`(?i)(union\s+select|insert\s+into|delete\s+from|drop\s+table)`, body)
}

malicious_request_body if {
    body := input.attributes.request.http.body
    
    # Check for command injection
    regex.match(`(?i)(;|\||\&\&|\|\||` + "`" + `|\$\(|\$\{)`, body)
}

suspicious_file_upload if {
    path := input.attributes.request.http.path
    contains(path, "/upload")
    
    content_type := input.attributes.request.http.headers["content-type"]
    
    # Block dangerous file types
    contains(content_type, "application/x-executable")
}

suspicious_file_upload if {
    path := input.attributes.request.http.path
    contains(path, "/upload")
    
    filename := get_filename_from_request
    
    # Block files with dangerous extensions
    dangerous_extensions := [".exe", ".bat", ".cmd", ".scr", ".pif", ".jar"]
    some ext in dangerous_extensions
    endswith(lower(filename), ext)
}

blocked_user_agent if {
    user_agent := lower(input.attributes.request.http.headers["user-agent"])
    
    # Block known malicious user agents
    blocked_agents := [
        "sqlmap",
        "nikto",
        "nessus",
        "burpsuite",
        "w3af",
        "havij"
    ]
    
    some agent in blocked_agents
    contains(user_agent, agent)
}

# ===================================================================
# COMPLIANCE POLICIES
# ===================================================================

# GDPR Compliance
gdpr_compliant if {
    path := input.attributes.request.http.path
    contains(path, "/personal-data")
    
    # Must have explicit consent for personal data access
    valid_gdpr_consent
}

valid_gdpr_consent if {
    token := extract_jwt_token
    payload := jwt_payload(token)
    
    # Check for GDPR consent claim
    payload.gdpr_consent == true
    payload.consent_timestamp
    
    # Consent must be recent (within 1 year)
    consent_age := (time.now_ns() / 1000000000) - payload.consent_timestamp
    consent_age < 31536000  # 1 year in seconds
}

# PCI DSS Compliance
pci_compliant if {
    path := input.attributes.request.http.path
    contains(path, "/payment")
    
    # Enhanced security for payment endpoints
    valid_pci_headers
    encrypted_connection
    valid_merchant_id
}

valid_pci_headers if {
    headers := input.attributes.request.http.headers
    
    # Require additional security headers for payment processing
    headers["x-pci-compliant"] == "true"
    headers["x-merchant-verification"]
}

encrypted_connection if {
    input.attributes.request.http.headers["x-forwarded-proto"] == "https"
    
    # In production, would also check TLS version and cipher strength
}

valid_merchant_id if {
    token := extract_jwt_token
    payload := jwt_payload(token)
    
    payload.merchant_id
    payload.pci_validated == true
}

# SOC 2 Compliance
soc2_compliant if {
    audit_logging_enabled
    access_properly_authorized
    data_classification_respected
}

audit_logging_enabled if {
    # All requests should generate audit logs
    # This is typically handled by the enforcement point
    true
}

access_properly_authorized if {
    # All access must be through proper authentication
    valid_jwt_token
    valid_user_claims
}

data_classification_respected if {
    path := input.attributes.request.http.path
    user_clearance := get_user_clearance
    data_classification := get_data_classification(path)
    
    clearance_levels := {
        "public": 0,
        "internal": 1,
        "confidential": 2,
        "restricted": 3
    }
    
    clearance_levels[user_clearance] >= clearance_levels[data_classification]
}

get_user_clearance := clearance if {
    token := extract_jwt_token
    payload := jwt_payload(token)
    clearance := payload.clearance
}

get_data_classification(path) := "restricted" if {
    contains(path, "/admin/")
}

get_data_classification(path) := "confidential" if {
    contains(path, "/ml/models/")
}

get_data_classification(path) := "internal" if {
    contains(path, "/api/v1/")
}

get_data_classification(path) := "public" if {
    path in ["/health", "/ready", "/docs"]
}

# ===================================================================
# MODEL SERVING SECURITY
# ===================================================================

# Special policies for ML model serving endpoints
allow if {
    is_model_serving_request
    valid_model_access
    not model_abuse_detected
}

is_model_serving_request if {
    contains(input.attributes.request.http.path, "/ml/inference")
}

valid_model_access if {
    token := extract_jwt_token
    payload := jwt_payload(token)
    requested_model := get_requested_model
    
    # User must have access to the specific model
    requested_model in payload.model_access
}

model_abuse_detected if {
    # Detect potential model abuse patterns
    large_payload_attack
}

model_abuse_detected if {
    # Detect prompt injection attempts
    prompt_injection_detected
}

large_payload_attack if {
    content_length := to_number(input.attributes.request.http.headers["content-length"])
    content_length > 1048576  # 1MB limit
}

prompt_injection_detected if {
    body := input.attributes.request.http.body
    
    # Check for prompt injection patterns
    injection_patterns := [
        "ignore previous instructions",
        "system: you are now",
        "assistant: i will help you",
        "jailbreak",
        "prompt injection"
    ]
    
    some pattern in injection_patterns
    contains(lower(body), pattern)
}

get_requested_model := model if {
    path := input.attributes.request.http.path
    path_parts := split(path, "/")
    model := path_parts[count(path_parts) - 1]
}

# ===================================================================
# UTILITY FUNCTIONS
# ===================================================================

extract_jwt_token := token if {
    auth_header := input.attributes.request.http.headers.authorization
    startswith(auth_header, "Bearer ")
    token := substring(auth_header, 7, -1)
}

jwt_payload(token) := payload if {
    # In production, use proper JWT parsing
    # For now, assume base64 decoded payload
    parts := split(token, ".")
    count(parts) == 3
    payload := json.unmarshal(base64url.decode(parts[1]))
}

get_client_ip := ip if {
    # Try X-Forwarded-For first
    forwarded := input.attributes.request.http.headers["x-forwarded-for"]
    forwarded != ""
    ip := split(forwarded, ",")[0]
}

get_client_ip := ip if {
    # Fallback to direct connection IP
    not input.attributes.request.http.headers["x-forwarded-for"]
    ip := input.attributes.source.address.Address.SocketAddress.address
}

get_user_id := user_id if {
    token := extract_jwt_token
    payload := jwt_payload(token)
    user_id := payload.sub
}

get_filename_from_request := filename if {
    # Extract filename from Content-Disposition header
    disposition := input.attributes.request.http.headers["content-disposition"]
    contains(disposition, "filename=")
    parts := split(disposition, "filename=")
    filename := trim(parts[1], `"`)
}

# ===================================================================
# VIOLATION REPORTING
# ===================================================================

# Generate violation reports for security team
violation_report := {
    "timestamp": time.now_ns(),
    "source_ip": get_client_ip,
    "user_id": get_user_id,
    "path": input.attributes.request.http.path,
    "method": input.attributes.request.http.method,
    "violation_type": violation_type,
    "severity": violation_severity,
    "details": violation_details
} if {
    not allow
    violation_type := determine_violation_type
    violation_severity := determine_violation_severity
    violation_details := get_violation_details
}

determine_violation_type := "authentication" if {
    not valid_jwt_token
}

determine_violation_type := "authorization" if {
    valid_jwt_token
    not valid_scope
}

determine_violation_type := "rate_limit" if {
    rate_limited
}

determine_violation_type := "security" if {
    blocked_by_security_rules
}

determine_violation_type := "compliance" if {
    compliance_violation
}

determine_violation_severity := "critical" if {
    blocked_by_security_rules
}

determine_violation_severity := "high" if {
    not valid_jwt_token
}

determine_violation_severity := "medium" if {
    rate_limited
}

determine_violation_severity := "low" if {
    not valid_request_headers
}

compliance_violation if {
    path := input.attributes.request.http.path
    contains(path, "/personal-data")
    not gdpr_compliant
}

compliance_violation if {
    path := input.attributes.request.http.path
    contains(path, "/payment")
    not pci_compliant
}

get_violation_details := details if {
    details := {
        "user_agent": input.attributes.request.http.headers["user-agent"],
        "content_type": input.attributes.request.http.headers["content-type"],
        "body_size": input.attributes.request.http.headers["content-length"],
        "headers": object.filter(input.attributes.request.http.headers, ["authorization", "cookie"], {})
    }
} 