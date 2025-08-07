#!/usr/bin/env python3
"""
Simple WebSocket Test
"""

import asyncio
import websockets

async def simple_test():
    """Simple connection test"""
    try:
        uri = "ws://localhost:8080"
        print(f"Connecting to {uri}...")
        
        async with websockets.connect(uri) as websocket:
            print("✅ Connected successfully!")
            
            # Send a simple message
            message = "Hello"
            print(f"Sending: {message}")
            await websocket.send(message)
            
            # Wait for response
            response = await websocket.recv()
            print(f"✅ Received: {response}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(simple_test()) 