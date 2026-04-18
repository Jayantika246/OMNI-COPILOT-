"""
Quick test script to verify chat endpoint is working.
Run this after starting the backend server.
"""
import requests
import json

# Test configuration
API_URL = "http://localhost:8000"
TEST_MESSAGE = "Hello, can you help me?"

def test_chat_endpoint():
    """Test the chat endpoint with a simple message."""
    
    # First, we need to login to get a token
    # For testing, you'll need valid credentials
    print("Testing chat endpoint...")
    print(f"API URL: {API_URL}")
    print(f"Test message: {TEST_MESSAGE}")
    print("\nNote: You need to be logged in to test this endpoint.")
    print("Please use the frontend to login first, then copy the token from localStorage.")
    
    # If you have a token, uncomment and use this:
    # token = "YOUR_TOKEN_HERE"
    # headers = {
    #     "Authorization": f"Bearer {token}",
    #     "Content-Type": "application/json"
    # }
    # 
    # data = {
    #     "message": TEST_MESSAGE,
    #     "conversation_id": None,
    #     "filter": "all"
    # }
    # 
    # response = requests.post(
    #     f"{API_URL}/api/chat",
    #     headers=headers,
    #     json=data,
    #     stream=True
    # )
    # 
    # print(f"\nResponse status: {response.status_code}")
    # 
    # if response.status_code == 200:
    #     print("\nStreaming response:")
    #     for line in response.iter_lines():
    #         if line:
    #             decoded_line = line.decode('utf-8')
    #             if decoded_line.startswith('data: '):
    #                 data = decoded_line[6:]
    #                 try:
    #                     parsed = json.loads(data)
    #                     print(f"  {parsed}")
    #                 except:
    #                     print(f"  {data}")
    # else:
    #     print(f"Error: {response.text}")

if __name__ == "__main__":
    test_chat_endpoint()
