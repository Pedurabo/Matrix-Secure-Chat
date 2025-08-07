#!/usr/bin/env python3
"""
Test Matrix WebSocket Server Connection
"""

import asyncio
import websockets
import json

async def test_matrix_connection():
    """Test the Matrix WebSocket server connection"""
    try:
        uri = "ws://localhost:8080"
        print(f"🔮 Connecting to Matrix: {uri}")
        
        async with websockets.connect(uri) as websocket:
            print("✅ Connected to Matrix successfully!")
            
            # Send a test message
            test_message = {
                "type": "chat",
                "message": "Hello from the Matrix!",
                "user_id": "test_matrix_user",
                "timestamp": "2025-08-07T22:15:00Z"
            }
            
            print(f"🔮 Sending Matrix message: {test_message}")
            await websocket.send(json.dumps(test_message))
            
            # Wait for response
            response = await websocket.recv()
            print(f"✅ Received Matrix response: {response}")
            
            # Send a system command
            system_message = {
                "type": "system",
                "command": "status"
            }
            
            print(f"🔮 Sending Matrix system command: {system_message}")
            await websocket.send(json.dumps(system_message))
            
            # Wait for response
            response = await websocket.recv()
            print(f"✅ Received Matrix system response: {response}")
            
    except Exception as e:
        print(f"❌ Matrix connection error: {e}")

if __name__ == "__main__":
    asyncio.run(test_matrix_connection()) 