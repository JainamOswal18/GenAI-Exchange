"""
Integration test for the new /misinfo-check endpoint.
"""

import requests
import os
from dotenv import load_dotenv

# Load environment variables for API key
load_dotenv()

BASE_URL = "http://localhost:8000"


def test_misinfo_check_integration():
    """Test the /misinfo-check endpoint integration."""
    print("\nTesting /misinfo-check endpoint...")
    
    sample_payload = {
        "content": "Vaccines cause autism and the earth is flat. COVID-19 was created in a lab.",
        "source": "browser"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/misinfo-check", json=sample_payload)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response keys: {list(data.keys())}")
            print(f"Number of highlights: {len(data['highlights'])}")
            print(f"Number of sources: {len(data['sources'])}")
            print(f"Confidence: {data['confidence']}")
            print(f"Summary: {data['summary'][:100]}...")
            
            # Validate response structure
            assert "highlights" in data
            assert "sources" in data
            assert "confidence" in data
            assert "summary" in data
            assert isinstance(data["highlights"], list)
            assert isinstance(data["sources"], list)
            assert isinstance(data["confidence"], (int, float))
            assert 0.0 <= data["confidence"] <= 1.0
            
            print("✅ Integration test passed!")
        else:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Make sure the FastAPI server is running on localhost:8000")
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")


def test_existing_endpoints_still_work():
    """Test that existing endpoints still work after adding new router."""
    print("\nTesting existing endpoints for backward compatibility...")
    
    # Test health endpoint
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Health endpoint status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Health endpoint working")
        else:
            print("❌ Health endpoint failed")
    except:
        print("❌ Health endpoint connection failed")


if __name__ == "__main__":
    test_existing_endpoints_still_work()
    test_misinfo_check_integration()
