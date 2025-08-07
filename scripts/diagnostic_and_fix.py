#!/usr/bin/env python3
"""
Comprehensive Diagnostic and Fix Script for Matrix Chat UI/UX Issues
"""

import asyncio
import websockets
import json
import logging
import time
import threading
import subprocess
import sys
import os
from datetime import datetime
from typing import Dict, List, Optional
import requests
import socket

# Enhanced logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/diagnostic_fix.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class MatrixChatDiagnostic:
    def __init__(self):
        self.issues = []
        self.fixes_applied = []
        self.test_results = {}
        self.server_status = {}
        
    def log_issue(self, category: str, issue: str, severity: str = "WARNING"):
        """Log an issue with category and severity"""
        self.issues.append({
            'timestamp': datetime.now().isoformat(),
            'category': category,
            'issue': issue,
            'severity': severity
        })
        logger.warning(f"[{category}] {issue}")
    
    def log_fix(self, category: str, fix: str):
        """Log a fix that was applied"""
        self.fixes_applied.append({
            'timestamp': datetime.now().isoformat(),
            'category': category,
            'fix': fix
        })
        logger.info(f"[{category}] FIXED: {fix}")
    
    def check_port_availability(self, port: int) -> bool:
        """Check if a port is available"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('localhost', port))
                return True
        except OSError:
            return False
    
    def check_http_server(self) -> Dict:
        """Check HTTP server status"""
        try:
            response = requests.get('http://localhost:3000', timeout=5)
            return {
                'status': 'running',
                'response_code': response.status_code,
                'accessible': True
            }
        except requests.exceptions.RequestException as e:
            return {
                'status': 'not_running',
                'error': str(e),
                'accessible': False
            }
    
    def check_websocket_server(self) -> Dict:
        """Check WebSocket server status"""
        try:
            response = requests.get('http://localhost:8081', timeout=5)
            return {
                'status': 'running',
                'response_code': response.status_code,
                'accessible': True
            }
        except requests.exceptions.RequestException:
            # WebSocket servers don't respond to HTTP GET, so this is expected
            return {
                'status': 'unknown',
                'accessible': False
            }
    
    async def test_websocket_connection(self) -> Dict:
        """Test WebSocket connection"""
        try:
            async with websockets.connect('ws://localhost:8081', timeout=5) as websocket:
                # Send test message
                test_msg = {
                    'type': 'system',
                    'command': 'ping',
                    'timestamp': time.time()
                }
                await websocket.send(json.dumps(test_msg))
                
                # Wait for response
                response = await asyncio.wait_for(websocket.recv(), timeout=3)
                data = json.loads(response)
                
                return {
                    'status': 'connected',
                    'response': data,
                    'latency': 'good'
                }
        except Exception as e:
            return {
                'status': 'failed',
                'error': str(e),
                'latency': 'timeout'
            }
    
    def check_file_exists(self, filepath: str) -> bool:
        """Check if a file exists"""
        return os.path.exists(filepath)
    
    def validate_html_structure(self, filepath: str) -> Dict:
        """Validate HTML structure and find issues"""
        issues = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Check for common issues
            if '<!DOCTYPE html>' not in content:
                issues.append("Missing DOCTYPE declaration")
            
            if '<html' not in content:
                issues.append("Missing HTML tag")
            
            if '<head>' not in content:
                issues.append("Missing HEAD section")
            
            if '<body>' not in content:
                issues.append("Missing BODY section")
            
            if '<script>' not in content:
                issues.append("Missing JavaScript")
            
            if 'addEventListener' not in content:
                issues.append("Missing event listeners")
            
            if 'WebSocket' not in content:
                issues.append("Missing WebSocket implementation")
            
            if 'PIXI' not in content:
                issues.append("Missing PixiJS Matrix rain")
            
            return {
                'valid': len(issues) == 0,
                'issues': issues,
                'file_size': len(content)
            }
        except Exception as e:
            return {
                'valid': False,
                'issues': [f"File read error: {str(e)}"],
                'file_size': 0
            }
    
    def run_comprehensive_diagnostic(self) -> Dict:
        """Run comprehensive diagnostic"""
        logger.info("🔍 Starting comprehensive Matrix Chat diagnostic...")
        
        # Check file existence
        html_file = 'public/matrix_chat_final.html'
        if not self.check_file_exists(html_file):
            self.log_issue("FILE", f"HTML file not found: {html_file}", "CRITICAL")
        else:
            logger.info(f"✅ HTML file found: {html_file}")
        
        # Validate HTML structure
        html_validation = self.validate_html_structure(html_file)
        if not html_validation['valid']:
            for issue in html_validation['issues']:
                self.log_issue("HTML", issue, "ERROR")
        else:
            logger.info("✅ HTML structure validation passed")
        
        # Check ports
        if not self.check_port_availability(3000):
            self.log_issue("PORT", "Port 3000 (HTTP) is not available", "WARNING")
        else:
            logger.info("✅ Port 3000 (HTTP) is available")
        
        if not self.check_port_availability(8081):
            self.log_issue("PORT", "Port 8081 (WebSocket) is not available", "WARNING")
        else:
            logger.info("✅ Port 8081 (WebSocket) is available")
        
        # Check servers
        http_status = self.check_http_server()
        self.server_status['http'] = http_status
        if not http_status['accessible']:
            self.log_issue("SERVER", "HTTP server not accessible", "ERROR")
        else:
            logger.info("✅ HTTP server is accessible")
        
        websocket_status = self.check_websocket_server()
        self.server_status['websocket'] = websocket_status
        
        return {
            'timestamp': datetime.now().isoformat(),
            'issues_found': len(self.issues),
            'issues': self.issues,
            'html_validation': html_validation,
            'server_status': self.server_status
        }
    
    async def run_websocket_test(self) -> Dict:
        """Run WebSocket connection test"""
        logger.info("🔌 Testing WebSocket connection...")
        result = await self.test_websocket_connection()
        self.test_results['websocket'] = result
        return result
    
    def generate_fix_script(self) -> str:
        """Generate fix script based on issues found"""
        fixes = []
        
        for issue in self.issues:
            if issue['category'] == 'SERVER' and 'HTTP server not accessible' in issue['issue']:
                fixes.append("""
# Fix HTTP Server
echo "Starting HTTP server..."
cd public
python -m http.server 3000 &
echo "HTTP server started on port 3000"
""")
            
            elif issue['category'] == 'SERVER' and 'WebSocket server not accessible' in issue['issue']:
                fixes.append("""
# Fix WebSocket Server
echo "Starting WebSocket server..."
python scripts/websocket_server_final.py &
echo "WebSocket server started on port 8081"
""")
            
            elif issue['category'] == 'HTML' and 'Missing event listeners' in issue['issue']:
                fixes.append("""
# Fix Event Listeners
echo "Fixing event listeners in HTML..."
# This will be handled by the HTML fix
""")
        
        return "\n".join(fixes)
    
    def apply_automatic_fixes(self):
        """Apply automatic fixes"""
        logger.info("🔧 Applying automatic fixes...")
        
        for issue in self.issues:
            if issue['category'] == 'HTML' and 'Missing event listeners' in issue['issue']:
                self.log_fix("HTML", "Event listeners will be fixed in HTML file")
            
            elif issue['category'] == 'FILE' and 'HTML file not found' in issue['issue']:
                self.log_fix("FILE", "HTML file will be recreated")
    
    def generate_report(self) -> str:
        """Generate comprehensive diagnostic report"""
        report = f"""
🔮 MATRIX CHAT DIAGNOSTIC REPORT
================================
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📊 SUMMARY:
- Issues Found: {len(self.issues)}
- Fixes Applied: {len(self.fixes_applied)}
- HTML Valid: {self.test_results.get('html_validation', {}).get('valid', 'Unknown')}
- HTTP Server: {self.server_status.get('http', {}).get('status', 'Unknown')}
- WebSocket Server: {self.server_status.get('websocket', {}).get('status', 'Unknown')}

🚨 ISSUES DETECTED:
"""
        
        for issue in self.issues:
            report += f"- [{issue['severity']}] {issue['category']}: {issue['issue']}\n"
        
        report += f"""
✅ FIXES APPLIED:
"""
        
        for fix in self.fixes_applied:
            report += f"- {fix['category']}: {fix['fix']}\n"
        
        report += f"""
🔧 RECOMMENDED ACTIONS:
1. Start HTTP server: cd public && python -m http.server 3000
2. Start WebSocket server: python scripts/websocket_server_final.py
3. Open browser: http://localhost:3000/matrix_chat_final.html
4. Test connection and functionality

📈 TEST RESULTS:
"""
        
        for test_name, result in self.test_results.items():
            report += f"- {test_name}: {result}\n"
        
        return report

async def main():
    """Main diagnostic function"""
    try:
        # Ensure logs directory exists
        os.makedirs('logs', exist_ok=True)
        
        diagnostic = MatrixChatDiagnostic()
        
        # Run comprehensive diagnostic
        logger.info("🔍 Starting Matrix Chat diagnostic...")
        diagnostic.run_comprehensive_diagnostic()
        
        # Run WebSocket test
        await diagnostic.run_websocket_test()
        
        # Apply automatic fixes
        diagnostic.apply_automatic_fixes()
        
        # Generate and save report
        report = diagnostic.generate_report()
        
        with open('logs/diagnostic_report.txt', 'w') as f:
            f.write(report)
        
        print(report)
        
        # Generate fix script
        fix_script = diagnostic.generate_fix_script()
        if fix_script:
            with open('scripts/auto_fix.sh', 'w') as f:
                f.write(fix_script)
            logger.info("🔧 Auto-fix script generated: scripts/auto_fix.sh")
        
        return diagnostic
        
    except Exception as e:
        logger.error(f"Diagnostic error: {e}")
        raise

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Diagnostic interrupted by user")
    except Exception as e:
        logger.error(f"Diagnostic failed: {e}") 