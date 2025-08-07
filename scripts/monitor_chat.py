#!/usr/bin/env python3
"""
Comprehensive Chat System Monitor
"""

import asyncio
import websockets
import json
import time
import requests
import threading
import logging
from datetime import datetime
import os

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/chat_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ChatMonitor:
    def __init__(self):
        self.stats = {
            'start_time': time.time(),
            'messages_sent': 0,
            'messages_received': 0,
            'errors': 0,
            'connection_attempts': 0,
            'successful_connections': 0,
            'failed_connections': 0,
            'last_ping': 0,
            'average_latency': 0,
            'uptime': 0
        }
        self.websocket = None
        self.is_connected = False
        self.monitoring = True
        
    def log_event(self, event_type, message, level='info'):
        """Log an event with timestamp"""
        timestamp = datetime.now().isoformat()
        log_message = f"[{timestamp}] [{event_type.upper()}] {message}"
        
        if level == 'error':
            logger.error(log_message)
            self.stats['errors'] += 1
        elif level == 'warning':
            logger.warning(log_message)
        else:
            logger.info(log_message)
    
    def check_http_server(self):
        """Check HTTP server status"""
        try:
            response = requests.get('http://localhost:3000', timeout=5)
            if response.status_code == 200:
                self.log_event('http', 'HTTP server is running and accessible')
                return True
            else:
                self.log_event('http', f'HTTP server returned status {response.status_code}', 'warning')
                return False
        except Exception as e:
            self.log_event('http', f'HTTP server check failed: {e}', 'error')
            return False
    
    async def check_websocket_server(self):
        """Check WebSocket server status"""
        try:
            async with websockets.connect('ws://localhost:8081', timeout=5) as ws:
                # Send test message
                test_msg = {
                    'type': 'system',
                    'command': 'ping',
                    'timestamp': time.time()
                }
                await ws.send(json.dumps(test_msg))
                
                # Wait for response
                response = await asyncio.wait_for(ws.recv(), timeout=3)
                data = json.loads(response)
                
                self.log_event('websocket', 'WebSocket server is responding correctly')
                return True
                
        except Exception as e:
            self.log_event('websocket', f'WebSocket server check failed: {e}', 'error')
            return False
    
    async def monitor_websocket_connection(self):
        """Monitor WebSocket connection continuously"""
        while self.monitoring:
            try:
                if not self.is_connected:
                    self.stats['connection_attempts'] += 1
                    self.log_event('connection', f'Attempting connection #{self.stats["connection_attempts"]}')
                    
                    async with websockets.connect('ws://localhost:8081', timeout=10) as ws:
                        self.websocket = ws
                        self.is_connected = True
                        self.stats['successful_connections'] += 1
                        self.log_event('connection', 'WebSocket connection established')
                        
                        # Monitor connection
                        while self.is_connected and self.monitoring:
                            try:
                                # Send ping every 30 seconds
                                if time.time() - self.stats['last_ping'] > 30:
                                    ping_msg = {
                                        'type': 'system',
                                        'command': 'ping',
                                        'timestamp': time.time()
                                    }
                                    await ws.send(json.dumps(ping_msg))
                                    self.stats['last_ping'] = time.time()
                                
                                # Wait for messages
                                message = await asyncio.wait_for(ws.recv(), timeout=35)
                                data = json.loads(message)
                                
                                if data.get('type') == 'pong':
                                    latency = time.time() - data.get('timestamp', time.time())
                                    self.stats['average_latency'] = (
                                        (self.stats['average_latency'] + latency) / 2
                                    )
                                    self.log_event('ping', f'Ping latency: {latency:.2f}ms')
                                else:
                                    self.stats['messages_received'] += 1
                                    self.log_event('message', f'Received: {data.get("type", "unknown")}')
                                
                            except asyncio.TimeoutError:
                                # No message received, continue monitoring
                                pass
                            except Exception as e:
                                self.log_event('websocket', f'Error in connection: {e}', 'error')
                                break
                        
            except Exception as e:
                self.stats['failed_connections'] += 1
                self.log_event('connection', f'Connection failed: {e}', 'error')
                self.is_connected = False
                
            # Wait before reconnecting
            if self.monitoring:
                await asyncio.sleep(5)
    
    def generate_report(self):
        """Generate monitoring report"""
        uptime = time.time() - self.stats['start_time']
        hours = int(uptime // 3600)
        minutes = int((uptime % 3600) // 60)
        seconds = int(uptime % 60)
        
        report = f"""
🔮 MATRIX CHAT MONITORING REPORT
================================
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📊 SYSTEM STATISTICS:
- Uptime: {hours:02d}:{minutes:02d}:{seconds:02d}
- Messages Sent: {self.stats['messages_sent']}
- Messages Received: {self.stats['messages_received']}
- Errors: {self.stats['errors']}
- Connection Attempts: {self.stats['connection_attempts']}
- Successful Connections: {self.stats['successful_connections']}
- Failed Connections: {self.stats['failed_connections']}
- Average Latency: {self.stats['average_latency']:.2f}ms

🔗 CONNECTION STATUS:
- WebSocket Connected: {'✅ Yes' if self.is_connected else '❌ No'}
- HTTP Server: {'✅ Running' if self.check_http_server() else '❌ Down'}

📈 PERFORMANCE METRICS:
- Success Rate: {(self.stats['successful_connections'] / max(1, self.stats['connection_attempts']) * 100):.1f}%
- Error Rate: {(self.stats['errors'] / max(1, self.stats['messages_sent'] + self.stats['messages_received']) * 100):.1f}%
- Message Throughput: {(self.stats['messages_sent'] + self.stats['messages_received']) / max(1, uptime / 60):.2f} msgs/min

🎯 RECOMMENDATIONS:
"""
        
        if self.stats['errors'] > 10:
            report += "- ⚠️ High error rate detected. Check server logs.\n"
        
        if self.stats['average_latency'] > 100:
            report += "- ⚠️ High latency detected. Check network performance.\n"
        
        if not self.is_connected:
            report += "- ❌ WebSocket not connected. Check server status.\n"
        
        if self.stats['successful_connections'] == 0:
            report += "- ❌ No successful connections. Check server configuration.\n"
        
        return report
    
    def save_report(self):
        """Save report to file"""
        try:
            os.makedirs('logs', exist_ok=True)
            report = self.generate_report()
            
            with open('logs/monitoring_report.txt', 'w') as f:
                f.write(report)
            
            self.log_event('report', 'Monitoring report saved to logs/monitoring_report.txt')
            
        except Exception as e:
            self.log_event('report', f'Failed to save report: {e}', 'error')
    
    async def run_monitoring(self):
        """Run the monitoring system"""
        self.log_event('monitor', 'Starting Matrix Chat monitoring system')
        
        # Start WebSocket monitoring in background
        websocket_task = asyncio.create_task(self.monitor_websocket_connection())
        
        # Periodic health checks
        while self.monitoring:
            try:
                # Check HTTP server
                self.check_http_server()
                
                # Update uptime
                self.stats['uptime'] = time.time() - self.stats['start_time']
                
                # Generate and save report every 5 minutes
                if int(self.stats['uptime']) % 300 == 0:
                    self.save_report()
                
                # Wait before next check
                await asyncio.sleep(30)
                
            except KeyboardInterrupt:
                self.log_event('monitor', 'Monitoring interrupted by user')
                break
            except Exception as e:
                self.log_event('monitor', f'Monitoring error: {e}', 'error')
                await asyncio.sleep(30)
        
        # Cleanup
        self.monitoring = False
        self.is_connected = False
        if websocket_task:
            websocket_task.cancel()
        
        self.log_event('monitor', 'Monitoring system stopped')

async def main():
    """Main function"""
    print("🔮 Matrix Chat Monitoring System")
    print("=" * 40)
    
    # Ensure logs directory exists
    os.makedirs('logs', exist_ok=True)
    
    # Create and run monitor
    monitor = ChatMonitor()
    
    try:
        await monitor.run_monitoring()
    except KeyboardInterrupt:
        print("\n⚠️ Monitoring interrupted by user")
    except Exception as e:
        print(f"\n❌ Monitoring error: {e}")
    finally:
        # Generate final report
        print("\n📊 Generating final report...")
        monitor.save_report()
        print(monitor.generate_report())

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⚠️ Monitoring stopped by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}") 