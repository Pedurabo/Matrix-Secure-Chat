#!/bin/bash

# Secure Chat System Startup Script
# Starts the enhanced chat server with Decoder-Only Transformer and Prompt Engineering Layer

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOGS_DIR="$PROJECT_ROOT/logs"
CONFIG_DIR="$PROJECT_ROOT/config"
AI_BRIDGE_PORT=8765
CHAT_SERVER_PORT=8080

# Logging function
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING: $1${NC}"
}

log_error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR: $1${NC}"
}

log_info() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')] INFO: $1${NC}"
}

# Check dependencies
check_dependencies() {
    log "Checking system dependencies..."
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 is required but not installed"
        exit 1
    fi
    
    # Check PHP
    if ! command -v php &> /dev/null; then
        log_error "PHP is required but not installed"
        exit 1
    fi
    
    # Check Composer
    if ! command -v composer &> /dev/null; then
        log_warning "Composer not found, some PHP dependencies may be missing"
    fi
    
    # Check required Python packages
    python3 -c "import torch, asyncio, websockets, uvloop" 2>/dev/null || {
        log_error "Required Python packages missing. Please install: torch websockets uvloop"
        log_info "Run: pip install torch websockets uvloop"
        exit 1
    }
    
    log "Dependencies check completed successfully"
}

# Setup directories
setup_directories() {
    log "Setting up directories..."
    
    mkdir -p "$LOGS_DIR"
    mkdir -p "$CONFIG_DIR"
    
    # Set permissions
    chmod 755 "$LOGS_DIR"
    chmod 755 "$CONFIG_DIR"
    
    log "Directories setup completed"
}

# Check if ports are available
check_ports() {
    log "Checking port availability..."
    
    if lsof -i:$AI_BRIDGE_PORT &> /dev/null; then
        log_error "AI Bridge port $AI_BRIDGE_PORT is already in use"
        exit 1
    fi
    
    if lsof -i:$CHAT_SERVER_PORT &> /dev/null; then
        log_error "Chat Server port $CHAT_SERVER_PORT is already in use"
        exit 1
    fi
    
    log "Ports are available"
}

# Start AI Bridge
start_ai_bridge() {
    log "Starting AI Bridge Service on port $AI_BRIDGE_PORT..."
    
    cd "$PROJECT_ROOT"
    
    # Start Python AI bridge in background
    python3 src/ai/chat_ai_bridge.py > "$LOGS_DIR/ai_bridge.log" 2>&1 &
    AI_BRIDGE_PID=$!
    
    # Wait a moment for the service to start
    sleep 3
    
    # Check if process is still running
    if kill -0 $AI_BRIDGE_PID 2>/dev/null; then
        log "AI Bridge Service started successfully (PID: $AI_BRIDGE_PID)"
        echo $AI_BRIDGE_PID > "$PROJECT_ROOT/ai_bridge.pid"
    else
        log_error "Failed to start AI Bridge Service"
        cat "$LOGS_DIR/ai_bridge.log"
        exit 1
    fi
}

# Start Chat Server
start_chat_server() {
    log "Starting Secure Chat Server on port $CHAT_SERVER_PORT..."
    
    cd "$PROJECT_ROOT"
    
    # Create PHP server script
    cat > "$PROJECT_ROOT/start_chat_server.php" << 'EOF'
<?php

require_once 'vendor/autoload.php';

use Ratchet\Server\IoServer;
use Ratchet\Http\HttpServer;
use Ratchet\WebSocket\WsServer;
use PenetrationTools\Chat\SecureChatServer;

// Create and start the server
$server = IoServer::factory(
    new HttpServer(
        new WsServer(
            new SecureChatServer()
        )
    ),
    8080
);

echo "Secure Chat Server started on port 8080\n";
$server->run();
EOF

    # Start PHP server in background
    php start_chat_server.php > "$LOGS_DIR/chat_server.log" 2>&1 &
    CHAT_SERVER_PID=$!
    
    # Wait a moment for the service to start
    sleep 3
    
    # Check if process is still running
    if kill -0 $CHAT_SERVER_PID 2>/dev/null; then
        log "Secure Chat Server started successfully (PID: $CHAT_SERVER_PID)"
        echo $CHAT_SERVER_PID > "$PROJECT_ROOT/chat_server.pid"
    else
        log_error "Failed to start Secure Chat Server"
        cat "$LOGS_DIR/chat_server.log"
        exit 1
    fi
}

# Monitor services
monitor_services() {
    log "Monitoring services..."
    
    # Function to check service health
    check_service_health() {
        local service_name=$1
        local pid_file=$2
        local port=$3
        
        if [ -f "$pid_file" ]; then
            local pid=$(cat "$pid_file")
            if kill -0 $pid 2>/dev/null; then
                if nc -z localhost $port 2>/dev/null; then
                    echo "✓ $service_name is running (PID: $pid, Port: $port)"
                else
                    echo "⚠ $service_name process running but port $port not accessible"
                fi
            else
                echo "✗ $service_name process not running"
                rm -f "$pid_file"
            fi
        else
            echo "✗ $service_name not started"
        fi
    }
    
    while true; do
        clear
        echo "=== Secure Chat System Status ==="
        echo "Time: $(date)"
        echo
        
        check_service_health "AI Bridge Service" "$PROJECT_ROOT/ai_bridge.pid" $AI_BRIDGE_PORT
        check_service_health "Chat Server" "$PROJECT_ROOT/chat_server.pid" $CHAT_SERVER_PORT
        
        echo
        echo "Log files:"
        echo "  AI Bridge: $LOGS_DIR/ai_bridge.log"
        echo "  Chat Server: $LOGS_DIR/chat_server.log"
        echo "  Secure Chat: $LOGS_DIR/secure_chat.log"
        echo
        echo "Press Ctrl+C to stop monitoring"
        
        sleep 10
    done
}

# Stop services
stop_services() {
    log "Stopping services..."
    
    # Stop AI Bridge
    if [ -f "$PROJECT_ROOT/ai_bridge.pid" ]; then
        local ai_pid=$(cat "$PROJECT_ROOT/ai_bridge.pid")
        if kill -0 $ai_pid 2>/dev/null; then
            kill $ai_pid
            log "AI Bridge Service stopped"
        fi
        rm -f "$PROJECT_ROOT/ai_bridge.pid"
    fi
    
    # Stop Chat Server
    if [ -f "$PROJECT_ROOT/chat_server.pid" ]; then
        local chat_pid=$(cat "$PROJECT_ROOT/chat_server.pid")
        if kill -0 $chat_pid 2>/dev/null; then
            kill $chat_pid
            log "Chat Server stopped"
        fi
        rm -f "$PROJECT_ROOT/chat_server.pid"
    fi
    
    # Clean up
    rm -f "$PROJECT_ROOT/start_chat_server.php"
    
    log "All services stopped"
}

# Trap to handle script termination
trap 'stop_services; exit 0' INT TERM

# Main execution
main() {
    case "${1:-start}" in
        start)
            log "Starting Secure Chat System with AI Integration..."
            check_dependencies
            setup_directories
            check_ports
            start_ai_bridge
            start_chat_server
            log "All services started successfully!"
            log_info "AI Bridge running on port $AI_BRIDGE_PORT"
            log_info "Chat Server running on port $CHAT_SERVER_PORT"
            log_info "Connect to: ws://localhost:$CHAT_SERVER_PORT"
            monitor_services
            ;;
        
        stop)
            stop_services
            ;;
        
        restart)
            stop_services
            sleep 2
            $0 start
            ;;
        
        status)
            echo "=== Service Status ==="
            if [ -f "$PROJECT_ROOT/ai_bridge.pid" ]; then
                local ai_pid=$(cat "$PROJECT_ROOT/ai_bridge.pid")
                if kill -0 $ai_pid 2>/dev/null; then
                    echo "AI Bridge Service: Running (PID: $ai_pid)"
                else
                    echo "AI Bridge Service: Not running"
                fi
            else
                echo "AI Bridge Service: Not started"
            fi
            
            if [ -f "$PROJECT_ROOT/chat_server.pid" ]; then
                local chat_pid=$(cat "$PROJECT_ROOT/chat_server.pid")
                if kill -0 $chat_pid 2>/dev/null; then
                    echo "Chat Server: Running (PID: $chat_pid)"
                else
                    echo "Chat Server: Not running"
                fi
            else
                echo "Chat Server: Not started"
            fi
            ;;
        
        logs)
            log "Showing recent logs..."
            echo "=== AI Bridge Logs ==="
            tail -n 20 "$LOGS_DIR/ai_bridge.log" 2>/dev/null || echo "No AI Bridge logs found"
            echo
            echo "=== Chat Server Logs ==="
            tail -n 20 "$LOGS_DIR/chat_server.log" 2>/dev/null || echo "No Chat Server logs found"
            ;;
        
        *)
            echo "Usage: $0 {start|stop|restart|status|logs}"
            echo
            echo "Commands:"
            echo "  start   - Start all services and monitor"
            echo "  stop    - Stop all services"
            echo "  restart - Restart all services"
            echo "  status  - Show service status"
            echo "  logs    - Show recent logs"
            exit 1
            ;;
    esac
}

# Run main function
main "$@" 