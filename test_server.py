"""
Test script for the MCP server
"""

import asyncio
import json
import subprocess
import sys
from pathlib import Path

async def test_mcp_server():
    """Test the MCP server by sending various tool calls"""
    
    # Get the current directory
    current_dir = Path(__file__).parent
    
    # Create the command to run the MCP server
    cmd = ["uv", "--directory", str(current_dir), "run", "server.py"]
    
    print("🧪 Testing MCP Server")
    print("=" * 40)
    
    # Test cases
    test_cases = [
        {
            "name": "Web Search",
            "method": "tools/call",
            "params": {
                "name": "web_search",
                "arguments": {"query": "LangGraph"}
            }
        },
        {
            "name": "Roll Dice",
            "method": "tools/call", 
            "params": {
                "name": "roll_dice",
                "arguments": {"notation": "2d6", "num_rolls": 1}
            }
        },
        {
            "name": "Text Utils - Uppercase",
            "method": "tools/call",
            "params": {
                "name": "text_utils",
                "arguments": {"text": "hello world", "operation": "uppercase"}
            }
        },
        {
            "name": "Get Quote",
            "method": "tools/call",
            "params": {
                "name": "get_quote",
                "arguments": {}
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. Testing {test_case['name']}...")
        
        # Create the MCP request
        request = {
            "jsonrpc": "2.0",
            "id": i,
            "method": test_case["method"],
            "params": test_case["params"]
        }
        
        try:
            # Run the MCP server and send the request
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            # Send the request
            request_json = json.dumps(request) + "\n"
            stdout, stderr = await process.communicate(input=request_json.encode())
            
            if process.returncode != 0:
                print(f"❌ Error running MCP server: {stderr.decode()}")
                continue
            
            # Parse the response
            response_lines = stdout.decode().strip().split('\n')
            response_found = False
            
            for line in response_lines:
                if line.strip():
                    try:
                        response = json.loads(line)
                        if "result" in response:
                            result = response["result"]
                            if "content" in result and len(result["content"]) > 0:
                                content = result["content"][0]["text"]
                                print(f"✅ Result: {content[:100]}{'...' if len(content) > 100 else ''}")
                                response_found = True
                                break
                        elif "error" in response:
                            print(f"❌ Error: {response['error']}")
                            response_found = True
                            break
                    except json.JSONDecodeError:
                        continue
            
            if not response_found:
                print("❌ No valid response received from MCP server")
                print(f"Raw output: {stdout.decode()}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
    
    print("\n✅ All tests completed!")

def test_direct_functions():
    """Test the MCP server functions directly"""
    print("\n🔧 Testing MCP Functions Directly")
    print("=" * 40)
    
    try:
        # Import the functions directly
        from server import web_search, roll_dice, text_utils, get_quote
        
        # Test web search
        print("\n1. Testing web_search...")
        result = web_search("Python programming")
        print(f"✅ Result: {result[:100]}{'...' if len(result) > 100 else ''}")
        
        # Test dice rolling
        print("\n2. Testing roll_dice...")
        result = roll_dice("2d6", 1)
        print(f"✅ Result: {result}")
        
        # Test text utils
        print("\n3. Testing text_utils...")
        result = text_utils("Hello World", "uppercase")
        print(f"✅ Result: {result}")
        
        # Test get quote
        print("\n4. Testing get_quote...")
        result = get_quote()
        print(f"✅ Result: {result}")
        
        print("\n✅ All direct function tests passed!")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

async def main():
    """Main test function"""
    print("🚀 Starting MCP Server Tests")
    print("=" * 50)
    
    # Test direct functions first (faster)
    test_direct_functions()
    
    # Test MCP server via subprocess
    await test_mcp_server()

if __name__ == "__main__":
    asyncio.run(main())
