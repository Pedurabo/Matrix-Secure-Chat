#!/usr/bin/env node

const { spawn, exec } = require('child_process');
const fs = require('fs');
const path = require('path');
const WebSocket = require('ws');

class MatrixChatProcessManager {
    constructor() {
        this.serverProcess = null;
        this.electronProcess = null;
        this.isServerRunning = false;
        this.isElectronRunning = false;
        this.restartAttempts = 0;
        this.maxRestartAttempts = 5;
        this.healthCheckInterval = null;
        this.serverPort = 8081;
        this.logFile = path.join(__dirname, 'logs', 'process-manager.log');
        
        // Ensure logs directory exists
        const logsDir = path.dirname(this.logFile);
        if (!fs.existsSync(logsDir)) {
            fs.mkdirSync(logsDir, { recursive: true });
        }
        
        this.log('🚀 Matrix Chat Process Manager initialized');
    }

    log(message) {
        const timestamp = new Date().toISOString();
        const logMessage = `[${timestamp}] ${message}`;
        console.log(logMessage);
        
        // Append to log file
        fs.appendFileSync(this.logFile, logMessage + '\n');
    }

    async startServer() {
        return new Promise((resolve, reject) => {
            this.log('🔮 Starting WebSocket server...');
            
            this.serverProcess = spawn('node', ['websocket_server.js'], {
                stdio: ['inherit', 'pipe', 'pipe'],
                cwd: __dirname
            });

            this.serverProcess.stdout.on('data', (data) => {
                const output = data.toString().trim();
                this.log(`[SERVER] ${output}`);
                
                if (output.includes('Server ready to accept connections')) {
                    this.isServerRunning = true;
                    this.log('✅ WebSocket server started successfully');
                    resolve();
                }
            });

            this.serverProcess.stderr.on('data', (data) => {
                this.log(`[SERVER ERROR] ${data.toString().trim()}`);
            });

            this.serverProcess.on('close', (code) => {
                this.log(`❌ WebSocket server exited with code ${code}`);
                this.isServerRunning = false;
                
                if (code !== 0 && this.restartAttempts < this.maxRestartAttempts) {
                    this.restartAttempts++;
                    this.log(`🔄 Restarting server (attempt ${this.restartAttempts}/${this.maxRestartAttempts})`);
                    setTimeout(() => this.startServer().catch(console.error), 5000);
                }
            });

            this.serverProcess.on('error', (error) => {
                this.log(`❌ Server process error: ${error.message}`);
                reject(error);
            });

            // Timeout if server doesn't start within 30 seconds
            setTimeout(() => {
                if (!this.isServerRunning) {
                    this.log('⏰ Server startup timeout');
                    reject(new Error('Server startup timeout'));
                }
            }, 30000);
        });
    }

    async startElectron() {
        return new Promise((resolve, reject) => {
            this.log('💻 Starting Electron application...');
            
            this.electronProcess = spawn('npm', ['start'], {
                stdio: ['inherit', 'pipe', 'pipe'],
                cwd: __dirname,
                shell: true
            });

            this.electronProcess.stdout.on('data', (data) => {
                const output = data.toString().trim();
                this.log(`[ELECTRON] ${output}`);
                
                if (output.includes('Matrix Chat Desktop App Started')) {
                    this.isElectronRunning = true;
                    this.log('✅ Electron application started successfully');
                    resolve();
                }
            });

            this.electronProcess.stderr.on('data', (data) => {
                const errorOutput = data.toString().trim();
                // Filter out common Electron warnings
                if (!errorOutput.includes('cache_util_win.cc') && 
                    !errorOutput.includes('gpu_disk_cache.cc')) {
                    this.log(`[ELECTRON ERROR] ${errorOutput}`);
                }
            });

            this.electronProcess.on('close', (code) => {
                this.log(`💻 Electron application exited with code ${code}`);
                this.isElectronRunning = false;
            });

            this.electronProcess.on('error', (error) => {
                this.log(`❌ Electron process error: ${error.message}`);
                reject(error);
            });

            // Timeout if Electron doesn't start within 60 seconds
            setTimeout(() => {
                if (!this.isElectronRunning) {
                    this.log('⏰ Electron startup timeout');
                    resolve(); // Don't reject, Electron might still be starting
                }
            }, 60000);
        });
    }

    async healthCheck() {
        return new Promise((resolve) => {
            this.log('🏥 Running health check...');
            
            const ws = new WebSocket(`ws://localhost:${this.serverPort}`);
            
            const timeout = setTimeout(() => {
                ws.close();
                this.log('❌ Health check failed: timeout');
                resolve(false);
            }, 5000);

            ws.on('open', () => {
                clearTimeout(timeout);
                
                // Send ping
                const pingMessage = {
                    type: 'system',
                    command: 'ping',
                    timestamp: Date.now()
                };
                
                ws.send(JSON.stringify(pingMessage));
            });

            ws.on('message', (data) => {
                try {
                    const message = JSON.parse(data.toString());
                    if (message.type === 'pong' || message.type === 'system') {
                        clearTimeout(timeout);
                        ws.close();
                        this.log('✅ Health check passed');
                        resolve(true);
                    }
                } catch (error) {
                    this.log(`❌ Health check message error: ${error.message}`);
                }
            });

            ws.on('error', (error) => {
                clearTimeout(timeout);
                this.log(`❌ Health check failed: ${error.message}`);
                resolve(false);
            });
        });
    }

    startHealthMonitoring() {
        this.log('🔍 Starting health monitoring...');
        
        this.healthCheckInterval = setInterval(async () => {
            const isHealthy = await this.healthCheck();
            
            if (!isHealthy && this.isServerRunning) {
                this.log('⚠️ Server unhealthy, attempting restart...');
                await this.restartServer();
            }
        }, 60000); // Check every minute
    }

    async restartServer() {
        this.log('🔄 Restarting WebSocket server...');
        
        if (this.serverProcess) {
            this.serverProcess.kill('SIGTERM');
            await new Promise(resolve => setTimeout(resolve, 2000));
        }
        
        try {
            await this.startServer();
            this.log('✅ Server restarted successfully');
        } catch (error) {
            this.log(`❌ Failed to restart server: ${error.message}`);
        }
    }

    async deployUpdate() {
        this.log('🚀 Deploying update...');
        
        try {
            // Pull latest changes
            await this.execCommand('git pull origin master');
            
            // Install dependencies
            await this.execCommand('npm install');
            
            // Run tests
            await this.execCommand('npm test');
            
            // Restart services
            await this.restartServer();
            
            this.log('✅ Update deployed successfully');
        } catch (error) {
            this.log(`❌ Update deployment failed: ${error.message}`);
        }
    }

    execCommand(command) {
        return new Promise((resolve, reject) => {
            exec(command, { cwd: __dirname }, (error, stdout, stderr) => {
                if (error) {
                    this.log(`❌ Command failed: ${command} - ${error.message}`);
                    reject(error);
                } else {
                    this.log(`✅ Command completed: ${command}`);
                    if (stdout) this.log(`[STDOUT] ${stdout.trim()}`);
                    if (stderr) this.log(`[STDERR] ${stderr.trim()}`);
                    resolve(stdout);
                }
            });
        });
    }

    async start() {
        this.log('🎬 Starting Matrix Chat application...');
        
        try {
            // Start WebSocket server first
            await this.startServer();
            
            // Wait a bit for server to stabilize
            await new Promise(resolve => setTimeout(resolve, 2000));
            
            // Start Electron application
            await this.startElectron();
            
            // Start health monitoring
            this.startHealthMonitoring();
            
            this.log('🎉 Matrix Chat application started successfully!');
            
        } catch (error) {
            this.log(`❌ Failed to start application: ${error.message}`);
            process.exit(1);
        }
    }

    async stop() {
        this.log('🛑 Stopping Matrix Chat application...');
        
        if (this.healthCheckInterval) {
            clearInterval(this.healthCheckInterval);
        }
        
        if (this.electronProcess) {
            this.electronProcess.kill('SIGTERM');
        }
        
        if (this.serverProcess) {
            this.serverProcess.kill('SIGTERM');
        }
        
        this.log('✅ Application stopped');
    }
}

// Handle command line arguments
const manager = new MatrixChatProcessManager();

process.on('SIGINT', async () => {
    await manager.stop();
    process.exit(0);
});

process.on('SIGTERM', async () => {
    await manager.stop();
    process.exit(0);
});

// Start the application
if (require.main === module) {
    const command = process.argv[2];
    
    switch (command) {
        case 'start':
            manager.start();
            break;
        case 'stop':
            manager.stop();
            break;
        case 'restart':
            manager.stop();
            setTimeout(() => manager.start(), 2000);
            break;
        case 'deploy':
            manager.deployUpdate();
            break;
        case 'health':
            manager.healthCheck().then(healthy => {
                console.log(`Health status: ${healthy ? 'OK' : 'FAILED'}`);
                process.exit(healthy ? 0 : 1);
            });
            break;
        default:
            console.log('Usage: node process_manager.js [start|stop|restart|deploy|health]');
            manager.start(); // Default to start
    }
}

module.exports = MatrixChatProcessManager; 