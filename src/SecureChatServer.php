<?php

namespace PenetrationTools\Chat;

use Ratchet\MessageComponentInterface;
use Ratchet\ConnectionInterface;
use Monolog\Logger;
use Monolog\Handler\StreamHandler;
use React\EventLoop\LoopInterface;
use React\Socket\SocketServer;

/**
 * Enhanced Secure Chat Server with AI Integration
 * Features:
 * - Decoder-Only Transformer integration
 * - Prompt Engineering Layer
 * - Role-based conversation management
 * - Security filtering and validation
 * - Real-time AI-powered responses
 */
class SecureChatServer implements MessageComponentInterface
{
    protected $clients;
    protected $logger;
    protected $sessions;
    protected $aiEngine;
    protected $promptLayer;
    protected $securityValidator;
    protected $rateLimiter;
    protected $encryptionHandler;

    public function __construct()
    {
        $this->clients = new \SplObjectStorage;
        $this->sessions = [];
        $this->logger = new Logger('secure_chat_server');
        $this->logger->pushHandler(new StreamHandler('logs/secure_chat.log', Logger::INFO));
        
        // Initialize AI components
        $this->initializeAIComponents();
        
        // Initialize security components
        $this->initializeSecurityComponents();
        
        $this->logger->info("Secure Chat Server with AI integration initialized");
    }

    private function initializeAIComponents()
    {
        // Initialize AI Engine wrapper for Python components
        $this->aiEngine = new AIEngineWrapper();
        $this->promptLayer = new PromptLayerWrapper();
        
        $this->logger->info("AI components initialized successfully");
    }

    private function initializeSecurityComponents()
    {
        $this->securityValidator = new SecurityValidator();
        $this->rateLimiter = new RateLimiter();
        $this->encryptionHandler = new EncryptionHandler();
        
        $this->logger->info("Security components initialized successfully");
    }

    public function onOpen(ConnectionInterface $conn)
    {
        $this->clients->attach($conn);
        $sessionId = $this->generateSessionId($conn);
        
        // Create session with default assistant role
        $session = [
            'id' => $sessionId,
            'connection_id' => $conn->resourceId,
            'user_id' => 'user_' . $conn->resourceId,
            'role' => 'assistant',
            'created_at' => date('Y-m-d H:i:s'),
            'last_activity' => time(),
            'message_count' => 0,
            'security_level' => 'basic',
            'conversation_history' => []
        ];
        
        $this->sessions[$sessionId] = $session;
        $conn->session_id = $sessionId;
        
        $this->logger->info("New secure connection established! Session: {$sessionId} (Connection: {$conn->resourceId})");
        
        // Initialize AI session
        try {
            $this->promptLayer->createSession($session['user_id'], 'assistant');
            
            // Send enhanced welcome message
            $welcomeMessage = $this->generateWelcomeMessage($session);
            $conn->send($this->encryptMessage($welcomeMessage));
            
        } catch (Exception $e) {
            $this->logger->error("Failed to initialize AI session: " . $e->getMessage());
            $this->sendErrorMessage($conn, "Failed to initialize AI assistance");
        }
    }

    public function onMessage(ConnectionInterface $from, $msg)
    {
        try {
            // Decrypt message
            $decryptedMsg = $this->encryptionHandler->decrypt($msg);
            $data = json_decode($decryptedMsg, true);
            
            if (!$data) {
                $data = [
                    'type' => 'message',
                    'content' => $decryptedMsg,
                    'timestamp' => date('Y-m-d H:i:s')
                ];
            }

            $sessionId = $from->session_id ?? null;
            if (!$sessionId || !isset($this->sessions[$sessionId])) {
                $this->sendErrorMessage($from, "Invalid session");
                return;
            }

            $session = &$this->sessions[$sessionId];

            // Rate limiting check
            if (!$this->rateLimiter->checkLimit($session['user_id'])) {
                $this->sendErrorMessage($from, "Rate limit exceeded. Please slow down.");
                return;
            }

            // Security validation
            $securityCheck = $this->securityValidator->validateMessage($data, $session);
            if (!$securityCheck['valid']) {
                $this->logger->warning("Security validation failed: " . $securityCheck['reason']);
                $this->sendErrorMessage($from, $securityCheck['message']);
                return;
            }

            // Update session activity
            $session['last_activity'] = time();
            $session['message_count']++;

            // Process message based on type
            switch ($data['type']) {
                case 'message':
                    $this->processUserMessage($from, $data, $session);
                    break;
                
                case 'role_switch':
                    $this->processRoleSwitch($from, $data, $session);
                    break;
                
                case 'system_command':
                    $this->processSystemCommand($from, $data, $session);
                    break;
                
                case 'ai_query':
                    $this->processAIQuery($from, $data, $session);
                    break;
                
                default:
                    $this->processUserMessage($from, $data, $session);
            }

        } catch (Exception $e) {
            $this->logger->error("Error processing message: " . $e->getMessage());
            $this->sendErrorMessage($from, "Error processing your message");
        }
    }

    private function processUserMessage(ConnectionInterface $from, array $data, array &$session)
    {
        $userMessage = $data['content'] ?? '';
        
        // Add to conversation history
        $session['conversation_history'][] = [
            'type' => 'user',
            'content' => $userMessage,
            'timestamp' => date('Y-m-d H:i:s')
        ];

        // Process through Prompt Engineering Layer
        try {
            $promptResult = $this->promptLayer->processUserInput(
                $session['id'],
                $userMessage,
                $data['template'] ?? 'basic_conversation'
            );

            if (!$promptResult['success']) {
                $this->sendErrorMessage($from, $promptResult['error']);
                return;
            }

            // Generate AI response using Transformer
            $aiResponse = $this->aiEngine->generateResponse(
                $promptResult['prompt'],
                [
                    'max_tokens' => 150,
                    'temperature' => 0.7,
                    'session_context' => $session
                ]
            );

            // Add AI response to history
            $session['conversation_history'][] = [
                'type' => 'assistant',
                'content' => $aiResponse['text'],
                'timestamp' => date('Y-m-d H:i:s'),
                'confidence' => $aiResponse['confidence'] ?? 0.8
            ];

            // Send response to user
            $response = [
                'type' => 'ai_response',
                'content' => $aiResponse['text'],
                'role' => $session['role'],
                'session_id' => $session['id'],
                'timestamp' => date('Y-m-d H:i:s'),
                'metadata' => [
                    'confidence' => $aiResponse['confidence'] ?? 0.8,
                    'tokens_used' => $aiResponse['tokens_used'] ?? 0,
                    'processing_time' => $aiResponse['processing_time'] ?? 0
                ]
            ];

            $from->send($this->encryptMessage(json_encode($response)));

            // Broadcast to other clients if applicable
            $this->broadcastMessage($from, $data, $session);

        } catch (Exception $e) {
            $this->logger->error("AI processing error: " . $e->getMessage());
            $this->sendErrorMessage($from, "AI assistant is temporarily unavailable");
        }
    }

    private function processRoleSwitch(ConnectionInterface $from, array $data, array &$session)
    {
        $newRole = $data['role'] ?? 'assistant';
        $validRoles = ['assistant', 'security_analyst', 'technical_support', 'system_admin'];

        if (!in_array($newRole, $validRoles)) {
            $this->sendErrorMessage($from, "Invalid role specified");
            return;
        }

        // Check role permissions
        if (!$this->checkRolePermissions($session['user_id'], $newRole)) {
            $this->sendErrorMessage($from, "Insufficient permissions for requested role");
            return;
        }

        // Switch role in prompt layer
        try {
            $switchResult = $this->promptLayer->switchRole($session['id'], $newRole);
            
            if ($switchResult) {
                $oldRole = $session['role'];
                $session['role'] = $newRole;
                
                $response = [
                    'type' => 'role_switched',
                    'old_role' => $oldRole,
                    'new_role' => $newRole,
                    'message' => "Role successfully switched to {$newRole}",
                    'timestamp' => date('Y-m-d H:i:s')
                ];

                $from->send($this->encryptMessage(json_encode($response)));
                
                $this->logger->info("Role switched from {$oldRole} to {$newRole} for session {$session['id']}");
            } else {
                $this->sendErrorMessage($from, "Failed to switch role");
            }
        } catch (Exception $e) {
            $this->logger->error("Role switch error: " . $e->getMessage());
            $this->sendErrorMessage($from, "Error during role switch");
        }
    }

    private function processSystemCommand(ConnectionInterface $from, array $data, array &$session)
    {
        $command = $data['command'] ?? '';
        
        // Validate system command permissions
        if (!$this->checkSystemCommandPermissions($session['user_id'], $command)) {
            $this->sendErrorMessage($from, "Insufficient permissions for system command");
            return;
        }

        switch ($command) {
            case 'session_info':
                $this->sendSessionInfo($from, $session);
                break;
            
            case 'clear_history':
                $session['conversation_history'] = [];
                $this->sendSuccessMessage($from, "Conversation history cleared");
                break;
            
            case 'security_status':
                $this->sendSecurityStatus($from, $session);
                break;
            
            case 'ai_status':
                $this->sendAIStatus($from);
                break;
            
            default:
                $this->sendErrorMessage($from, "Unknown system command");
        }
    }

    private function processAIQuery(ConnectionInterface $from, array $data, array &$session)
    {
        $query = $data['query'] ?? '';
        $queryType = $data['query_type'] ?? 'general';

        // Specialized AI query processing
        try {
            $result = $this->aiEngine->processSpecializedQuery(
                $query,
                $queryType,
                $session
            );

            $response = [
                'type' => 'ai_query_response',
                'query_type' => $queryType,
                'result' => $result,
                'timestamp' => date('Y-m-d H:i:s')
            ];

            $from->send($this->encryptMessage(json_encode($response)));

        } catch (Exception $e) {
            $this->logger->error("AI query error: " . $e->getMessage());
            $this->sendErrorMessage($from, "Failed to process AI query");
        }
    }

    public function onClose(ConnectionInterface $conn)
    {
        $this->clients->detach($conn);
        
        $sessionId = $conn->session_id ?? null;
        if ($sessionId && isset($this->sessions[$sessionId])) {
            // End AI session
            try {
                $this->promptLayer->endSession($sessionId);
            } catch (Exception $e) {
                $this->logger->error("Error ending AI session: " . $e->getMessage());
            }
            
            unset($this->sessions[$sessionId]);
            $this->logger->info("Session {$sessionId} ended and cleaned up");
        }
        
        $this->logger->info("Connection {$conn->resourceId} has disconnected");
    }

    public function onError(ConnectionInterface $conn, \Exception $e)
    {
        $this->logger->error("An error has occurred: {$e->getMessage()}");
        $this->sendErrorMessage($conn, "Server error occurred");
        $conn->close();
    }

    private function generateSessionId(ConnectionInterface $conn): string
    {
        return 'session_' . md5($conn->resourceId . microtime(true) . mt_rand());
    }

    private function generateWelcomeMessage(array $session): string
    {
        $message = [
            'type' => 'system',
            'subtype' => 'welcome',
            'message' => 'Welcome to the Enhanced Secure Chat with AI Assistant!',
            'session_id' => $session['id'],
            'current_role' => $session['role'],
            'features' => [
                'AI-powered responses',
                'Role-based assistance',
                'Security filtering',
                'Real-time support'
            ],
            'available_commands' => [
                '/switch-role [role]',
                '/session-info',
                '/clear-history',
                '/help'
            ],
            'timestamp' => date('Y-m-d H:i:s')
        ];

        return json_encode($message);
    }

    private function encryptMessage(string $message): string
    {
        // Use encryption handler for message security
        return $this->encryptionHandler->encrypt($message);
    }

    private function sendErrorMessage(ConnectionInterface $conn, string $error)
    {
        $message = [
            'type' => 'error',
            'message' => $error,
            'timestamp' => date('Y-m-d H:i:s')
        ];

        $conn->send($this->encryptMessage(json_encode($message)));
    }

    private function sendSuccessMessage(ConnectionInterface $conn, string $message)
    {
        $response = [
            'type' => 'success',
            'message' => $message,
            'timestamp' => date('Y-m-d H:i:s')
        ];

        $conn->send($this->encryptMessage(json_encode($response)));
    }

    private function broadcastMessage(ConnectionInterface $from, array $data, array $session)
    {
        $broadcastData = [
            'type' => 'broadcast',
            'user' => $session['user_id'],
            'content' => $data['content'],
            'role' => $session['role'],
            'timestamp' => date('Y-m-d H:i:s')
        ];

        foreach ($this->clients as $client) {
            if ($from !== $client) {
                $client->send($this->encryptMessage(json_encode($broadcastData)));
            }
        }
    }

    private function checkRolePermissions(string $userId, string $role): bool
    {
        // Implement role-based access control
        $permissions = [
            'assistant' => ['basic'],
            'technical_support' => ['basic', 'support'],
            'security_analyst' => ['basic', 'security'],
            'system_admin' => ['basic', 'admin']
        ];

        // In real implementation, check user permissions against database
        return true; // Simplified for demo
    }

    private function checkSystemCommandPermissions(string $userId, string $command): bool
    {
        // Implement command-based access control
        $restrictedCommands = ['security_status', 'ai_status'];
        
        if (in_array($command, $restrictedCommands)) {
            // Check if user has admin privileges
            return $this->checkRolePermissions($userId, 'system_admin');
        }
        
        return true;
    }

    private function sendSessionInfo(ConnectionInterface $conn, array $session)
    {
        $sessionInfo = [
            'type' => 'session_info',
            'data' => [
                'session_id' => $session['id'],
                'role' => $session['role'],
                'created_at' => $session['created_at'],
                'message_count' => $session['message_count'],
                'security_level' => $session['security_level'],
                'conversation_length' => count($session['conversation_history'])
            ],
            'timestamp' => date('Y-m-d H:i:s')
        ];

        $conn->send($this->encryptMessage(json_encode($sessionInfo)));
    }

    private function sendSecurityStatus(ConnectionInterface $conn, array $session)
    {
        $securityStatus = [
            'type' => 'security_status',
            'data' => [
                'encryption_active' => true,
                'rate_limiting_active' => true,
                'security_level' => $session['security_level'],
                'last_security_check' => date('Y-m-d H:i:s'),
                'threats_blocked' => $this->securityValidator->getThreatsBlocked()
            ],
            'timestamp' => date('Y-m-d H:i:s')
        ];

        $conn->send($this->encryptMessage(json_encode($securityStatus)));
    }

    private function sendAIStatus(ConnectionInterface $conn)
    {
        $aiStatus = [
            'type' => 'ai_status',
            'data' => [
                'transformer_status' => $this->aiEngine->getStatus(),
                'prompt_layer_status' => $this->promptLayer->getStatus(),
                'active_sessions' => count($this->sessions),
                'total_messages_processed' => array_sum(array_column($this->sessions, 'message_count'))
            ],
            'timestamp' => date('Y-m-d H:i:s')
        ];

        $conn->send($this->encryptMessage(json_encode($aiStatus)));
    }

    public function getStats(): array
    {
        return [
            'active_connections' => count($this->clients),
            'active_sessions' => count($this->sessions),
            'total_messages' => array_sum(array_column($this->sessions, 'message_count')),
            'roles_distribution' => array_count_values(array_column($this->sessions, 'role'))
        ];
    }
}

/**
 * AI Engine Wrapper for Python Transformer Integration
 */
class AIEngineWrapper
{
    private $pythonProcess;
    private $logger;

    public function __construct()
    {
        $this->logger = new Logger('ai_engine');
        $this->logger->pushHandler(new StreamHandler('logs/ai_engine.log', Logger::INFO));
        $this->initializePythonBridge();
    }

    private function initializePythonBridge()
    {
        // Initialize Python process for transformer inference
        // This would typically use a process pool or async communication
        $this->logger->info("AI Engine wrapper initialized");
    }

    public function generateResponse(string $prompt, array $options = []): array
    {
        // Simulate AI response generation
        // In real implementation, this would call the Python transformer
        $response = [
            'text' => "This is an AI-generated response based on the transformer model.",
            'confidence' => 0.85,
            'tokens_used' => 42,
            'processing_time' => 0.25
        ];

        return $response;
    }

    public function processSpecializedQuery(string $query, string $type, array $context): array
    {
        // Process specialized queries based on type
        return [
            'answer' => "Specialized response for {$type} query",
            'confidence' => 0.9,
            'sources' => []
        ];
    }

    public function getStatus(): array
    {
        return [
            'status' => 'active',
            'model_loaded' => true,
            'last_inference' => date('Y-m-d H:i:s')
        ];
    }
}

/**
 * Prompt Layer Wrapper for Python Integration
 */
class PromptLayerWrapper
{
    private $logger;
    private $activeSessions;

    public function __construct()
    {
        $this->logger = new Logger('prompt_layer');
        $this->logger->pushHandler(new StreamHandler('logs/prompt_layer.log', Logger::INFO));
        $this->activeSessions = [];
    }

    public function createSession(string $userId, string $role): string
    {
        $sessionId = 'pl_' . md5($userId . microtime(true));
        $this->activeSessions[$sessionId] = [
            'user_id' => $userId,
            'role' => $role,
            'created_at' => time()
        ];
        
        return $sessionId;
    }

    public function processUserInput(string $sessionId, string $input, string $template): array
    {
        // Process through prompt engineering layer
        return [
            'success' => true,
            'prompt' => "Processed prompt for: {$input}",
            'template_used' => $template
        ];
    }

    public function switchRole(string $sessionId, string $newRole): bool
    {
        if (isset($this->activeSessions[$sessionId])) {
            $this->activeSessions[$sessionId]['role'] = $newRole;
            return true;
        }
        return false;
    }

    public function endSession(string $sessionId): bool
    {
        if (isset($this->activeSessions[$sessionId])) {
            unset($this->activeSessions[$sessionId]);
            return true;
        }
        return false;
    }

    public function getStatus(): array
    {
        return [
            'status' => 'active',
            'active_sessions' => count($this->activeSessions)
        ];
    }
}

/**
 * Security Validator for Chat Messages
 */
class SecurityValidator
{
    private $threatsBlocked = 0;
    
    public function validateMessage(array $data, array $session): array
    {
        // Implement security validation logic
        $content = $data['content'] ?? '';
        
        // Check for malicious patterns
        $maliciousPatterns = [
            '/script\s*>/i',
            '/<iframe/i',
            '/javascript:/i',
            '/on\w+\s*=/i'
        ];
        
        foreach ($maliciousPatterns as $pattern) {
            if (preg_match($pattern, $content)) {
                $this->threatsBlocked++;
                return [
                    'valid' => false,
                    'reason' => 'Malicious content detected',
                    'message' => 'Your message contains potentially harmful content'
                ];
            }
        }
        
        return ['valid' => true];
    }
    
    public function getThreatsBlocked(): int
    {
        return $this->threatsBlocked;
    }
}

/**
 * Rate Limiter for Message Processing
 */
class RateLimiter
{
    private $userLimits = [];
    private $maxMessagesPerMinute = 30;
    
    public function checkLimit(string $userId): bool
    {
        $now = time();
        $windowStart = $now - 60; // 1 minute window
        
        if (!isset($this->userLimits[$userId])) {
            $this->userLimits[$userId] = [];
        }
        
        // Remove old timestamps
        $this->userLimits[$userId] = array_filter(
            $this->userLimits[$userId],
            function($timestamp) use ($windowStart) {
                return $timestamp > $windowStart;
            }
        );
        
        // Check if under limit
        if (count($this->userLimits[$userId]) < $this->maxMessagesPerMinute) {
            $this->userLimits[$userId][] = $now;
            return true;
        }
        
        return false;
    }
}

/**
 * Encryption Handler for Message Security
 */
class EncryptionHandler
{
    private $key;
    
    public function __construct()
    {
        // In production, use proper key management
        $this->key = hash('sha256', 'secure_chat_key_' . date('Y-m-d'), true);
    }
    
    public function encrypt(string $data): string
    {
        // Simple encryption for demo - use proper encryption in production
        $iv = random_bytes(16);
        $encrypted = openssl_encrypt($data, 'AES-256-CBC', $this->key, 0, $iv);
        return base64_encode($iv . $encrypted);
    }
    
    public function decrypt(string $data): string
    {
        try {
            $data = base64_decode($data);
            $iv = substr($data, 0, 16);
            $encrypted = substr($data, 16);
            return openssl_decrypt($encrypted, 'AES-256-CBC', $this->key, 0, $iv);
        } catch (Exception $e) {
            // If decryption fails, assume it's unencrypted (backward compatibility)
            return base64_decode($data) ?: $data;
        }
    }
} 