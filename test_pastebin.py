import requests
import time
import threading
import sys
import os
import signal
import subprocess

# Configuration
URL = 'http://localhost:5000/1/log'
RAW_URL_TEMPLATE = 'http://localhost:5000/1/raw/{}'

def test_pastebin():
    print("Testing Pastebin Server...")
    
    # 1. Start the server (assuming it's running or we start it)
    # Ideally, for a test script, we might want to ensure it's up.
    # For now, we assume the user or another process starts it, 
    # OR we try to connect and fail if not up.
    
    # Let's try to ping the server structure by sending a request
    
    payload = {'content': 'This is a test crash log.\nLine 2.\nLine 3.'}
    
    try:
        print(f"Sending POST request to {URL}...")
        response = requests.post(URL, data=payload)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Body: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("SUCCESS: Log uploaded successfully.")
                paste_id = data.get('id')
                print(f"Paste ID: {paste_id}")
                print(f"URL: {data.get('url')}")
                print(f"Raw URL: {data.get('raw')}")
                
                # 2. Verify Raw Content
                raw_url = data.get('raw')
                print(f"Verifying raw content at {raw_url}...")
                raw_response = requests.get(raw_url)
                
                if raw_response.status_code == 200 and raw_response.text == payload['content']:
                    print("SUCCESS: Raw content matches uploaded content.")
                else:
                    print("FAILURE: Raw content verification failed.")
                    print(f"Expected: {payload['content']}")
                    print(f"Got: {raw_response.text}")
                    
            else:
                print("FAILURE: API returned success=False")
        else:
            print("FAILURE: Status code was not 200")
            
    except requests.exceptions.ConnectionError:
        print("FAILURE: Could not connect to server. Is it running?")

if __name__ == "__main__":
    test_pastebin()
