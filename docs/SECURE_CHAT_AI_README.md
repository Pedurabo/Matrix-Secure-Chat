# 🔒 Secure Chat System with AI Integration

A sophisticated real-time chat application featuring **Decoder-Only Transformer** architecture and **Prompt Engineering Layer** for advanced AI-powered conversations with enterprise-grade security.

## 🚀 Features

### Core AI Components

#### 1. **Decoder-Only Transformer**
- **Attention Mechanisms**: Multi-head self-attention for understanding text relationships
- **Autoregressive Generation**: Step-by-step token generation for natural responses
- **Causal Masking**: Prevents information leakage during generation
- **Configurable Architecture**: Customizable model parameters (heads, layers, dimensions)
- **Security-Aware Processing**: Built-in content filtering and validation

#### 2. **Prompt Engineering Layer**
- **System-Level Instructions**: Role-based behavior and instruction-following logic
- **Multiple Roles**: Assistant, Security Analyst, Technical Support, System Admin
- **Template System**: Structured prompts for different interaction types
- **Security Validation**: Input sanitization and prompt injection protection
- **Session Management**: Persistent conversation context with role switching

#### 3. **Enhanced Security Features**
- **End-to-End Encryption**: Message encryption with AES-256-CBC
- **Rate Limiting**: Configurable request throttling per user
- **Content Filtering**: Pattern-based security validation
- **Role-Based Access Control**: Hierarchical permission system
- **Audit Logging**: Comprehensive activity tracking

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Web Client (HTML/JS)                     │
│  • Real-time chat interface                                │
│  • Role selection and switching                            │
│  • Security status monitoring                              │
│  • Performance metrics display                             │
└─────────────────────┬───────────────────────────────────────┘
                      │ WebSocket (Port 8080)
                      │
┌─────────────────────▼───────────────────────────────────────┐
│              Secure Chat Server (PHP)                      │
│  • Connection management                                    │
│  • Message routing and broadcasting                        │
│  • Session handling                                        │
│  • Security validation                                     │
└─────────────────────┬───────────────────────────────────────┘
                      │ WebSocket Bridge (Port 8765)
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                AI Bridge Service (Python)                  │
│  • Transformer inference                                   │
│  • Prompt engineering processing                           │
│  • Session management                                      │
│  • Performance optimization                                │
└─────────────────────┬───────────────────────────────────────┘
                      │
        ┌─────────────┴─────────────┐
        │                           │
┌───────▼────────┐      ┌───────────▼────────┐
│   Transformer  │      │ Prompt Engineering │
│     Engine     │      │       Layer        │
│                │      │                    │
│ • Multi-head   │      │ • Role management  │
│   attention    │      │ • Template system  │
│ • Causal mask  │      │ • Security filter  │
│ • Generation   │      │ • Instruction      │
│   control      │      │   parsing          │
└────────────────┘      └────────────────────┘
```

## 📦 Installation

### Prerequisites

- **Python 3.8+** with pip
- **PHP 7.4+** with Composer
- **Node.js** (optional, for development)

### Required Python Packages

```bash
pip install -r requirements.txt
```

**Core Dependencies:**
- `torch>=2.0.0` - PyTorch for transformer implementation
- `websockets>=11.0.0` - WebSocket server for Python bridge
- `uvloop>=0.17.0` - High-performance event loop
- `asyncio-mqtt>=0.11.0` - Async communication
- `psutil>=5.9.0` - System monitoring
- `loguru>=0.7.0` - Advanced logging

### PHP Dependencies

```bash
composer install
```

**Required Packages:**
- `ratchet/pawl` - WebSocket server
- `monolog/monolog` - Logging framework
- `react/socket` - Async networking

## 🚀 Quick Start

### Windows (PowerShell)

```powershell
# Start the complete system
.\scripts\start_secure_chat.ps1 start

# Check status
.\scripts\start_secure_chat.ps1 status

# View logs
.\scripts\start_secure_chat.ps1 logs

# Stop services
.\scripts\start_secure_chat.ps1 stop
```

### Linux/macOS (Bash)

```bash
# Make script executable
chmod +x scripts/start_secure_chat.sh

# Start the complete system
./scripts/start_secure_chat.sh start

# Check status
./scripts/start_secure_chat.sh status

# Stop services
./scripts/start_secure_chat.sh stop
```

### Manual Startup

1. **Start AI Bridge Service:**
```bash
python src/ai/chat_ai_bridge.py
```

2. **Start Chat Server:**
```bash
php -r "
require 'vendor/autoload.php';
use Ratchet\Server\IoServer;
use Ratchet\Http\HttpServer;
use Ratchet\WebSocket\WsServer;
use PenetrationTools\Chat\SecureChatServer;

IoServer::factory(
    new HttpServer(new WsServer(new SecureChatServer())), 8080
)->run();"
```

3. **Access Web Client:**
Open `public/secure_chat_client.html` in your browser.

## 🎯 Usage

### Basic Chat

1. **Connect**: Open the web client and wait for connection
2. **Send Messages**: Type and send messages normally
3. **AI Responses**: Receive intelligent responses from the AI assistant

### Role Switching

```javascript
// Switch to Security Analyst role
/switch-role security_analyst

// Switch to Technical Support role
/switch-role technical_support

// Switch back to Assistant
/switch-role assistant
```

### System Commands

```javascript
// Get session information
/session-info

// Clear conversation history
/clear-history

// Check security status
/security-status

// View AI system status
/ai-status
```

### Advanced Configuration

**Temperature Control**: Adjust response creativity (0.1-2.0)
**Max Tokens**: Control response length (10-300)
**Role Permissions**: Configure access levels per role

## 🔧 Configuration

### AI Bridge Configuration (`config/chat_ai_bridge.json`)

```json
{
  "host": "localhost",
  "port": 8765,
  "vocab_size": 10000,
  "transformer": {
    "d_model": 512,
    "n_heads": 8,
    "n_layers": 6,
    "d_ff": 2048,
    "max_len": 1024,
    "dropout": 0.1
  },
  "security": {
    "enable_rate_limiting": true,
    "max_requests_per_minute": 60,
    "enable_content_filtering": true
  }
}
```

### Transformer Parameters

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| `d_model` | Model dimension | 512 | 128-2048 |
| `n_heads` | Attention heads | 8 | 1-32 |
| `n_layers` | Transformer layers | 6 | 1-24 |
| `d_ff` | Feed-forward dimension | 2048 | 512-8192 |
| `max_len` | Maximum sequence length | 1024 | 128-4096 |
| `dropout` | Dropout rate | 0.1 | 0.0-0.5 |

## 🛡️ Security Features

### Input Validation
- **Prompt Injection Protection**: Detects and blocks malicious instructions
- **Content Filtering**: Removes sensitive data patterns
- **Length Limits**: Prevents resource exhaustion attacks
- **Pattern Matching**: Blocks known attack vectors

### Encryption
- **Message Encryption**: AES-256-CBC for all communications
- **Key Management**: Secure key generation and rotation
- **Transport Security**: WebSocket Secure (WSS) support

### Access Control
- **Role-Based Permissions**: Hierarchical access levels
- **Session Management**: Secure session handling
- **Rate Limiting**: Per-user request throttling
- **Audit Logging**: Comprehensive activity tracking

## 📊 Performance Monitoring

### Real-Time Metrics
- **Response Times**: Average AI inference time
- **Message Throughput**: Messages processed per second
- **Memory Usage**: System resource utilization
- **Connection Quality**: WebSocket connection health
- **Error Rates**: Failed requests and errors

### Logging Levels
- **DEBUG**: Detailed execution flow
- **INFO**: General operational information
- **WARNING**: Potential issues and recoverable errors
- **ERROR**: Serious errors requiring attention
- **CRITICAL**: System failures

## 🔍 Troubleshooting

### Common Issues

#### 1. **Connection Failed**
```bash
# Check if services are running
.\scripts\start_secure_chat.ps1 status

# Verify ports are available
netstat -an | findstr ":8080\|:8765"

# Check logs for errors
.\scripts\start_secure_chat.ps1 logs
```

#### 2. **AI Bridge Not Responding**
```bash
# Check Python dependencies
python -c "import torch, websockets, uvloop"

# Restart AI bridge
python src/ai/chat_ai_bridge.py

# Check configuration
cat config/chat_ai_bridge.json
```

#### 3. **PHP Server Issues**
```bash
# Check PHP version
php --version

# Install dependencies
composer install

# Check autoloader
php -r "require 'vendor/autoload.php'; echo 'OK';"
```

### Performance Optimization

#### Memory Usage
- **Reduce Model Size**: Decrease `d_model` and `n_layers`
- **Limit Context**: Reduce `max_len` parameter
- **Batch Processing**: Group requests for efficiency

#### Response Speed
- **GPU Acceleration**: Use CUDA-enabled PyTorch
- **Model Quantization**: Reduce precision for faster inference
- **Caching**: Enable response caching for common queries

## 📚 API Reference

### WebSocket Message Types

#### Client → Server

```json
{
  "type": "message",
  "content": "Hello, AI assistant!",
  "options": {
    "temperature": 0.8,
    "max_tokens": 150
  }
}
```

```json
{
  "type": "role_switch",
  "role": "security_analyst"
}
```

```json
{
  "type": "system_command",
  "command": "session_info"
}
```

#### Server → Client

```json
{
  "type": "ai_response",
  "content": "Hello! How can I assist you today?",
  "role": "assistant",
  "metadata": {
    "confidence": 0.95,
    "tokens_used": 42,
    "processing_time": 0.25
  }
}
```

```json
{
  "type": "role_switched",
  "old_role": "assistant",
  "new_role": "security_analyst",
  "message": "Role successfully switched"
}
```

### Python AI Bridge API

#### Generate Response
```python
async def generate_response(prompt: str, options: dict) -> dict:
    """Generate AI response using transformer model"""
```

#### Create Session
```python
async def create_session(user_id: str, role_type: str) -> str:
    """Create new conversation session"""
```

#### Switch Role
```python
async def switch_role(session_id: str, new_role: str) -> bool:
    """Switch user role in existing session"""
```

## 🤝 Contributing

### Development Setup

1. **Clone Repository**
```bash
git clone <repository-url>
cd secure-chat-ai
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
composer install
```

3. **Run Tests**
```bash
python -m pytest tests/
php vendor/bin/phpunit tests/
```

### Code Standards
- **Python**: PEP 8 compliance, type hints
- **PHP**: PSR-12 coding standard
- **JavaScript**: ES6+ features, JSDoc comments
- **Documentation**: Markdown with clear examples

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **PyTorch Team** - Transformer implementation foundation
- **Ratchet/ReactPHP** - WebSocket server framework
- **OpenAI** - Transformer architecture inspiration
- **Security Community** - Best practices and vulnerability research

---

**🔒 Security Notice**: This system includes advanced AI capabilities. Always review and validate AI-generated content, especially in security-sensitive contexts. Regularly update dependencies and monitor for security advisories.

**📞 Support**: For issues, questions, or contributions, please open an issue in the project repository or contact the development team. 