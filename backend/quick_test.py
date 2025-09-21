#!/usr/bin/env python3
"""Quick integration test for the new endpoint."""

import requests
import json

def test_endpoint():
    print("Testing /misinfo-check endpoint...")
    
    try:
        response = requests.post(
            "http://localhost:8000/misinfo-check",
            json={
                "content": "Vaccines cause autism",
                "source": "browser"
            },
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Response received successfully!")
            print(f"📊 Highlights: {len(data.get('highlights', []))}")
            print(f"📚 Sources: {len(data.get('sources', []))}")
            print(f"🎓 Tutorials: {len(data.get('tutorials', []))}")
            print(f"🎯 Confidence: {data.get('confidence', 'N/A')}")
            
            if data.get('tutorials'):
                print(f"📖 First tutorial: {data['tutorials'][0].get('title', 'No title')}")
                print(f"🏷️  Tutorial type: {data['tutorials'][0].get('type', 'No type')}")
            
            return True
        else:
            print(f"❌ Request failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_endpoint()
    if success:
        print("\n🎉 Integration test PASSED!")
    else:
        print("\n❌ Integration test FAILED!")
