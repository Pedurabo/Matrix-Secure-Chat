#!/usr/bin/env python3
"""
Simple WebSocket Test Client
"""

import asyncio
import websockets
import json
import time

async def test_websocket():
    """Test the WebSocket server"""
    try:
        print("🔍 Testing WebSocket connection...")
        
        async with websockets.connect('ws://localhost:8081') as websocket:
            print("✅ Connected to WebSocket server!")
            
            # Send a test message
            test_message = {
                'type': 'chat',
                'message': 'Hello from test client!',
                'timestamp': time.time()
            }
            
            print(f"📤 Sending: {test_message}")
            await websocket.send(json.dumps(test_message))
            
            # Wait for response
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                print(f"📥 Received: {response}")
                
                # Parse response
                data = json.loads(response)
                print(f"✅ Server responded with: {data.get('type', 'unknown')} message")
                
            except asyncio.TimeoutError:
                print("⚠️ No response received within 5 seconds")
            
            # Send ping
            ping_message = {
                'type': 'system',
                'command': 'ping',
                'timestamp': time.time()
            }
            
            print(f"🏓 Sending ping...")
            await websocket.send(json.dumps(ping_message))
            
            try:
                pong_response = await asyncio.wait_for(websocket.recv(), timeout=3.0)
                print(f"🏓 Pong received: {pong_response}")
            except asyncio.TimeoutError:
                print("⚠️ No pong received")
                
    except Exception as e:
        print(f"❌ WebSocket test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_websocket()) 