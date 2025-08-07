# Secure Chat System Startup Script (PowerShell)
# Starts the enhanced chat server with Decoder-Only Transformer and Prompt Engineering Layer

param(
    [Parameter(Position=0)]
    [ValidateSet("start", "stop", "restart", "status", "logs")]
    [string]$Action = "start"
)

# Configuration
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$LogsDir = Join-Path $ProjectRoot "logs"
$ConfigDir = Join-Path $ProjectRoot "config"
$AIBridgePort = 8765
$ChatServerPort = 8080

# Colors for output
$ColorGreen = "Green"
$ColorRed = "Red"
$ColorYellow = "Yellow"
$ColorBlue = "Blue"

function Write-LogMessage {
    param(
        [string]$Message,
        [string]$Color = "White"
    )
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Write-Host "[$timestamp] $Message" -ForegroundColor $Color
}

function Write-ErrorMessage {
    param([string]$Message)
    Write-LogMessage "ERROR: $Message" -Color $ColorRed
}

function Write-WarningMessage {
    param([string]$Message)
    Write-LogMessage "WARNING: $Message" -Color $ColorYellow
}

function Write-InfoMessage {
    param([string]$Message)
    Write-LogMessage "INFO: $Message" -Color $ColorBlue
}

function Write-SuccessMessage {
    param([string]$Message)
    Write-LogMessage $Message -Color $ColorGreen
}

function Test-Dependencies {
    Write-SuccessMessage "Checking system dependencies..."
    
    # Check Python
    try {
        $pythonVersion = python --version 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-ErrorMessage "Python 3 is required but not installed"
            exit 1
        }
        Write-InfoMessage "Found Python: $pythonVersion"
    } catch {
        Write-ErrorMessage "Python 3 is required but not installed"
        exit 1
    }
    
    # Check PHP
    try {
        $phpVersion = php --version 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-ErrorMessage "PHP is required but not installed"
            exit 1
        }
        Write-InfoMessage "Found PHP: $($phpVersion.Split("`n")[0])"
    } catch {
        Write-ErrorMessage "PHP is required but not installed"
        exit 1
    }
    
    # Check Composer
    try {
        composer --version 2>$null | Out-Null
        if ($LASTEXITCODE -ne 0) {
            Write-WarningMessage "Composer not found, some PHP dependencies may be missing"
        }
    } catch {
        Write-WarningMessage "Composer not found, some PHP dependencies may be missing"
    }
    
    # Check Python packages
    try {
        python -c "import torch, asyncio, websockets, uvloop" 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-ErrorMessage "Required Python packages missing. Please install: torch websockets uvloop"
            Write-InfoMessage "Run: pip install torch websockets uvloop"
            exit 1
        }
    } catch {
        Write-ErrorMessage "Required Python packages missing"
        exit 1
    }
    
    Write-SuccessMessage "Dependencies check completed successfully"
}

function Initialize-Directories {
    Write-SuccessMessage "Setting up directories..."
    
    if (!(Test-Path $LogsDir)) {
        New-Item -ItemType Directory -Path $LogsDir -Force | Out-Null
    }
    
    if (!(Test-Path $ConfigDir)) {
        New-Item -ItemType Directory -Path $ConfigDir -Force | Out-Null
    }
    
    Write-SuccessMessage "Directories setup completed"
}

function Test-Ports {
    Write-SuccessMessage "Checking port availability..."
    
    $aiBridgeInUse = Get-NetTCPConnection -LocalPort $AIBridgePort -ErrorAction SilentlyContinue
    if ($aiBridgeInUse) {
        Write-ErrorMessage "AI Bridge port $AIBridgePort is already in use"
        exit 1
    }
    
    $chatServerInUse = Get-NetTCPConnection -LocalPort $ChatServerPort -ErrorAction SilentlyContinue
    if ($chatServerInUse) {
        Write-ErrorMessage "Chat Server port $ChatServerPort is already in use"
        exit 1
    }
    
    Write-SuccessMessage "Ports are available"
}

function Start-AIBridge {
    Write-SuccessMessage "Starting AI Bridge Service on port $AIBridgePort..."
    
    Set-Location $ProjectRoot
    
    # Start Python AI bridge
    $aiBridgeLogPath = Join-Path $LogsDir "ai_bridge.log"
    $aiBridgeProcess = Start-Process -FilePath "python" -ArgumentList "src/ai/chat_ai_bridge.py" -RedirectStandardOutput $aiBridgeLogPath -RedirectStandardError $aiBridgeLogPath -PassThru -WindowStyle Hidden
    
    Start-Sleep -Seconds 3
    
    if (!$aiBridgeProcess.HasExited) {
        Write-SuccessMessage "AI Bridge Service started successfully (PID: $($aiBridgeProcess.Id))"
        $aiBridgeProcess.Id | Out-File (Join-Path $ProjectRoot "ai_bridge.pid") -Encoding ASCII
        return $aiBridgeProcess
    } else {
        Write-ErrorMessage "Failed to start AI Bridge Service"
        Get-Content $aiBridgeLogPath -ErrorAction SilentlyContinue | Write-Host
        exit 1
    }
}

function Start-ChatServer {
    Write-SuccessMessage "Starting Secure Chat Server on port $ChatServerPort..."
    
    Set-Location $ProjectRoot
    
    # Create PHP server script
    $phpServerScript = @"
<?php

require_once 'vendor/autoload.php';

use Ratchet\Server\IoServer;
use Ratchet\Http\HttpServer;
use Ratchet\WebSocket\WsServer;
use PenetrationTools\Chat\SecureChatServer;

// Create and start the server
`$server = IoServer::factory(
    new HttpServer(
        new WsServer(
            new SecureChatServer()
        )
    ),
    8080
);

echo "Secure Chat Server started on port 8080\n";
`$server->run();
"@
    
    $phpServerScript | Out-File "start_chat_server.php" -Encoding UTF8
    
    # Start PHP server
    $chatServerLogPath = Join-Path $LogsDir "chat_server.log"
    $chatServerProcess = Start-Process -FilePath "php" -ArgumentList "start_chat_server.php" -RedirectStandardOutput $chatServerLogPath -RedirectStandardError $chatServerLogPath -PassThru -WindowStyle Hidden
    
    Start-Sleep -Seconds 3
    
    if (!$chatServerProcess.HasExited) {
        Write-SuccessMessage "Secure Chat Server started successfully (PID: $($chatServerProcess.Id))"
        $chatServerProcess.Id | Out-File (Join-Path $ProjectRoot "chat_server.pid") -Encoding ASCII
        return $chatServerProcess
    } else {
        Write-ErrorMessage "Failed to start Secure Chat Server"
        Get-Content $chatServerLogPath -ErrorAction SilentlyContinue | Write-Host
        exit 1
    }
}

function Stop-Services {
    Write-SuccessMessage "Stopping services..."
    
    # Stop AI Bridge
    $aiBridgePidFile = Join-Path $ProjectRoot "ai_bridge.pid"
    if (Test-Path $aiBridgePidFile) {
        $aiPid = Get-Content $aiBridgePidFile -ErrorAction SilentlyContinue
        if ($aiPid) {
            try {
                Stop-Process -Id $aiPid -Force -ErrorAction SilentlyContinue
                Write-SuccessMessage "AI Bridge Service stopped"
            } catch {
                Write-WarningMessage "Could not stop AI Bridge Service (PID: $aiPid)"
            }
        }
        Remove-Item $aiBridgePidFile -ErrorAction SilentlyContinue
    }
    
    # Stop Chat Server
    $chatServerPidFile = Join-Path $ProjectRoot "chat_server.pid"
    if (Test-Path $chatServerPidFile) {
        $chatPid = Get-Content $chatServerPidFile -ErrorAction SilentlyContinue
        if ($chatPid) {
            try {
                Stop-Process -Id $chatPid -Force -ErrorAction SilentlyContinue
                Write-SuccessMessage "Chat Server stopped"
            } catch {
                Write-WarningMessage "Could not stop Chat Server (PID: $chatPid)"
            }
        }
        Remove-Item $chatServerPidFile -ErrorAction SilentlyContinue
    }
    
    # Clean up
    $phpServerFile = Join-Path $ProjectRoot "start_chat_server.php"
    if (Test-Path $phpServerFile) {
        Remove-Item $phpServerFile -ErrorAction SilentlyContinue
    }
    
    Write-SuccessMessage "All services stopped"
}

function Show-ServiceStatus {
    Write-Host "=== Service Status ===" -ForegroundColor White
    
    $aiBridgePidFile = Join-Path $ProjectRoot "ai_bridge.pid"
    if (Test-Path $aiBridgePidFile) {
        $aiPid = Get-Content $aiBridgePidFile -ErrorAction SilentlyContinue
        if ($aiPid) {
            $aiProcess = Get-Process -Id $aiPid -ErrorAction SilentlyContinue
            if ($aiProcess) {
                Write-Host "AI Bridge Service: Running (PID: $aiPid)" -ForegroundColor Green
            } else {
                Write-Host "AI Bridge Service: Not running" -ForegroundColor Red
            }
        } else {
            Write-Host "AI Bridge Service: Not running" -ForegroundColor Red
        }
    } else {
        Write-Host "AI Bridge Service: Not started" -ForegroundColor Yellow
    }
    
    $chatServerPidFile = Join-Path $ProjectRoot "chat_server.pid"
    if (Test-Path $chatServerPidFile) {
        $chatPid = Get-Content $chatServerPidFile -ErrorAction SilentlyContinue
        if ($chatPid) {
            $chatProcess = Get-Process -Id $chatPid -ErrorAction SilentlyContinue
            if ($chatProcess) {
                Write-Host "Chat Server: Running (PID: $chatPid)" -ForegroundColor Green
            } else {
                Write-Host "Chat Server: Not running" -ForegroundColor Red
            }
        } else {
            Write-Host "Chat Server: Not running" -ForegroundColor Red
        }
    } else {
        Write-Host "Chat Server: Not started" -ForegroundColor Yellow
    }
}

function Show-Logs {
    Write-SuccessMessage "Showing recent logs..."
    
    Write-Host "=== AI Bridge Logs ===" -ForegroundColor White
    $aiBridgeLogPath = Join-Path $LogsDir "ai_bridge.log"
    if (Test-Path $aiBridgeLogPath) {
        Get-Content $aiBridgeLogPath -Tail 20
    } else {
        Write-Host "No AI Bridge logs found"
    }
    
    Write-Host ""
    Write-Host "=== Chat Server Logs ===" -ForegroundColor White
    $chatServerLogPath = Join-Path $LogsDir "chat_server.log"
    if (Test-Path $chatServerLogPath) {
        Get-Content $chatServerLogPath -Tail 20
    } else {
        Write-Host "No Chat Server logs found"
    }
}

function Start-Monitoring {
    Write-SuccessMessage "Starting service monitoring..."
    Write-InfoMessage "Press Ctrl+C to stop monitoring"
    
    try {
        while ($true) {
            Clear-Host
            Write-Host "=== Secure Chat System Status ===" -ForegroundColor White
            Write-Host "Time: $(Get-Date)" -ForegroundColor Gray
            Write-Host ""
            
            Show-ServiceStatus
            
            Write-Host ""
            Write-Host "Log files:" -ForegroundColor White
            Write-Host "  AI Bridge: $LogsDir\ai_bridge.log" -ForegroundColor Gray
            Write-Host "  Chat Server: $LogsDir\chat_server.log" -ForegroundColor Gray
            Write-Host "  Secure Chat: $LogsDir\secure_chat.log" -ForegroundColor Gray
            Write-Host ""
            Write-Host "Press Ctrl+C to stop monitoring" -ForegroundColor Yellow
            
            Start-Sleep -Seconds 10
        }
    } catch {
        Write-Host ""
        Write-SuccessMessage "Monitoring stopped"
    }
}

# Main execution
switch ($Action) {
    "start" {
        Write-SuccessMessage "Starting Secure Chat System with AI Integration..."
        Test-Dependencies
        Initialize-Directories
        Test-Ports
        
        $aiBridgeProcess = Start-AIBridge
        $chatServerProcess = Start-ChatServer
        
        Write-SuccessMessage "All services started successfully!"
        Write-InfoMessage "AI Bridge running on port $AIBridgePort"
        Write-InfoMessage "Chat Server running on port $ChatServerPort"
        Write-InfoMessage "Connect to: ws://localhost:$ChatServerPort"
        Write-InfoMessage "Web Client: file://$ProjectRoot/public/secure_chat_client.html"
        
        Start-Monitoring
    }
    
    "stop" {
        Stop-Services
    }
    
    "restart" {
        Stop-Services
        Start-Sleep -Seconds 2
        & $MyInvocation.MyCommand.Path "start"
    }
    
    "status" {
        Show-ServiceStatus
    }
    
    "logs" {
        Show-Logs
    }
    
    default {
        Write-Host "Usage: .\start_secure_chat.ps1 [start|stop|restart|status|logs]" -ForegroundColor White
        Write-Host ""
        Write-Host "Commands:" -ForegroundColor White
        Write-Host "  start   - Start all services and monitor" -ForegroundColor Gray
        Write-Host "  stop    - Stop all services" -ForegroundColor Gray
        Write-Host "  restart - Restart all services" -ForegroundColor Gray
        Write-Host "  status  - Show service status" -ForegroundColor Gray
        Write-Host "  logs    - Show recent logs" -ForegroundColor Gray
        exit 1
    }
} 