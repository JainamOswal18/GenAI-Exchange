#!/usr/bin/env python3
"""
Comprehensive Integration Tests for MediCheck Truth Guardian
Tests the complete pipeline from request to response including tutorials.
"""

import requests
import json
import time
import sys
from typing import Dict, Any

BASE_URL = "http://localhost:8000"

def test_health_endpoint():
    """Test health endpoint availability."""
    print("🏥 Testing /health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert data["status"] == "healthy", f"Expected healthy status, got {data}"
        print("✅ Health endpoint working correctly")
        return True
    except Exception as e:
        print(f"❌ Health endpoint failed: {str(e)}")
        return False

def test_misinfo_check_endpoint_basic():
    """Test basic misinformation check functionality."""
    print("🔍 Testing /misinfo-check endpoint (basic)...")
    try:
        payload = {
            "content": "The Earth is flat and vaccines are dangerous.",
            "source": "browser"
        }
        
        response = requests.post(
            f"{BASE_URL}/misinfo-check", 
            json=payload, 
            timeout=60
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        
        # Verify response structure
        required_fields = ["highlights", "sources", "confidence", "summary", "tutorials"]
        for field in required_fields:
            assert field in data, f"Missing required field: {field}"
        
        # Verify data types
        assert isinstance(data["highlights"], list), "highlights should be a list"
        assert isinstance(data["sources"], list), "sources should be a list"
        assert isinstance(data["confidence"], (int, float)), "confidence should be numeric"
        assert isinstance(data["summary"], str), "summary should be a string"
        assert isinstance(data["tutorials"], list), "tutorials should be a list"
        
        print(f"✅ Basic endpoint test passed")
        print(f"   📊 Found {len(data['highlights'])} highlights")
        print(f"   📚 Found {len(data['sources'])} sources")
        print(f"   🎓 Found {len(data['tutorials'])} tutorials")
        print(f"   🎯 Confidence: {data['confidence']:.2f}")
        
        return data
        
    except Exception as e:
        print(f"❌ Basic endpoint test failed: {str(e)}")
        return None

def test_misinfo_check_with_medical_content():
    """Test with medical misinformation content."""
    print("💊 Testing medical misinformation detection...")
    try:
        payload = {
            "content": "Vaccines cause autism and ivermectin cures COVID-19. Natural immunity is always better than vaccines.",
            "source": "browser"
        }
        
        response = requests.post(
            f"{BASE_URL}/misinfo-check", 
            json=payload, 
            timeout=60
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should have medical sources
        medical_sources = [s for s in data["sources"] if s["source_type"] in ["government", "academic"]]
        assert len(medical_sources) > 0, "Should have medical/government sources"
        
        # Should have educational tutorials
        assert len(data["tutorials"]) > 0, "Should generate educational tutorials"
        
        # Check tutorial types
        tutorial_types = [t["type"] for t in data["tutorials"]]
        expected_types = ["fact_checking", "source_verification", "misinformation_tactics"]
        has_relevant_type = any(t_type in expected_types for t_type in tutorial_types)
        assert has_relevant_type, f"Should have relevant tutorial types, got: {tutorial_types}"
        
        print(f"✅ Medical content test passed")
        print(f"   🏥 Found {len(medical_sources)} medical sources")
        print(f"   📖 Tutorial types: {tutorial_types}")
        
        return data
        
    except Exception as e:
        print(f"❌ Medical content test failed: {str(e)}")
        return None

def test_tutorial_structure():
    """Test tutorial structure and content quality."""
    print("🎓 Testing tutorial structure and quality...")
    try:
        payload = {
            "content": "SHOCKING: Scientists HIDE the truth! This miracle cure will change everything!",
            "source": "browser"
        }
        
        response = requests.post(
            f"{BASE_URL}/misinfo-check", 
            json=payload, 
            timeout=60
        )
        
        assert response.status_code == 200
        data = response.json()
        
        tutorials = data["tutorials"]
        assert len(tutorials) > 0, "Should generate tutorials"
        
        # Test first tutorial structure
        tutorial = tutorials[0]
        required_tutorial_fields = [
            "title", "type", "level", "content", 
            "key_points", "examples", "warning_signs", "tips"
        ]
        
        for field in required_tutorial_fields:
            assert field in tutorial, f"Tutorial missing field: {field}"
        
        # Test content quality
        assert len(tutorial["title"]) > 10, "Title should be descriptive"
        assert len(tutorial["content"]) > 50, "Content should be substantial"
        assert len(tutorial["key_points"]) > 0, "Should have key points"
        assert len(tutorial["tips"]) > 0, "Should have practical tips"
        
        # Test tutorial types and levels
        valid_types = [
            "clickbait", "emotional_manipulation", "deepfakes", 
            "source_verification", "fact_checking", "logical_fallacies",
            "confirmation_bias", "misinformation_tactics"
        ]
        valid_levels = ["beginner", "intermediate", "advanced"]
        
        assert tutorial["type"] in valid_types, f"Invalid tutorial type: {tutorial['type']}"
        assert tutorial["level"] in valid_levels, f"Invalid tutorial level: {tutorial['level']}"
        
        print(f"✅ Tutorial structure test passed")
        print(f"   📝 Tutorial: '{tutorial['title']}'")
        print(f"   🏷️  Type: {tutorial['type']}, Level: {tutorial['level']}")
        print(f"   📋 Key points: {len(tutorial['key_points'])}")
        print(f"   💡 Tips: {len(tutorial['tips'])}")
        
        return True
        
    except Exception as e:
        print(f"❌ Tutorial structure test failed: {str(e)}")
        return False

def test_different_source_types():
    """Test different source types (browser, mobile, whatsapp)."""
    print("📱 Testing different source types...")
    try:
        sources = ["browser", "mobile", "whatsapp"]
        content = "Breaking news: This shocking discovery will amaze you!"
        
        for source in sources:
            payload = {
                "content": content,
                "source": source
            }
            
            response = requests.post(
                f"{BASE_URL}/misinfo-check", 
                json=payload, 
                timeout=30
            )
            
            assert response.status_code == 200, f"Failed for source: {source}"
            data = response.json()
            assert "tutorials" in data, f"Missing tutorials for source: {source}"
            
            print(f"   ✅ {source.capitalize()} source working")
        
        print("✅ All source types working correctly")
        return True
        
    except Exception as e:
        print(f"❌ Source types test failed: {str(e)}")
        return False

def test_error_handling():
    """Test error handling for invalid requests."""
    print("⚠️  Testing error handling...")
    try:
        # Test empty content
        response = requests.post(
            f"{BASE_URL}/misinfo-check", 
            json={"content": "", "source": "browser"},
            timeout=10
        )
        assert response.status_code == 400, "Should reject empty content"
        
        # Test invalid source
        response = requests.post(
            f"{BASE_URL}/misinfo-check", 
            json={"content": "test", "source": "invalid"},
            timeout=10
        )
        assert response.status_code == 422, "Should reject invalid source"
        
        # Test missing fields
        response = requests.post(
            f"{BASE_URL}/misinfo-check", 
            json={"content": "test"},
            timeout=10
        )
        assert response.status_code == 422, "Should reject missing source"
        
        print("✅ Error handling working correctly")
        return True
        
    except Exception as e:
        print(f"❌ Error handling test failed: {str(e)}")
        return False

def test_performance():
    """Test response times and performance."""
    print("⚡ Testing performance...")
    try:
        payload = {
            "content": "This is a simple test message for performance testing.",
            "source": "browser"
        }
        
        start_time = time.time()
        response = requests.post(
            f"{BASE_URL}/misinfo-check", 
            json=payload, 
            timeout=120
        )
        end_time = time.time()
        
        response_time = end_time - start_time
        
        assert response.status_code == 200
        assert response_time < 120, f"Response too slow: {response_time:.2f}s"
        
        print(f"✅ Performance test passed")
        print(f"   ⏱️  Response time: {response_time:.2f} seconds")
        
        return True
        
    except Exception as e:
        print(f"❌ Performance test failed: {str(e)}")
        return False

def run_integration_tests():
    """Run all integration tests."""
    print("🚀 Starting MediCheck Truth Guardian Integration Tests")
    print("=" * 60)
    
    # Wait for server to start
    print("⏳ Waiting for server to start...")
    time.sleep(3)
    
    tests = [
        test_health_endpoint,
        test_misinfo_check_endpoint_basic,
        test_misinfo_check_with_medical_content,
        test_tutorial_structure,
        test_different_source_types,
        test_error_handling,
        test_performance,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            result = test()
            if result:
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {str(e)}")
            failed += 1
        print("-" * 40)
    
    print("\n📊 INTEGRATION TEST RESULTS")
    print("=" * 60)
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"📈 Success Rate: {(passed/(passed+failed)*100):.1f}%")
    
    if failed == 0:
        print("\n🎉 ALL INTEGRATION TESTS PASSED!")
        return True
    else:
        print(f"\n⚠️  {failed} tests failed. Please review the issues above.")
        return False

if __name__ == "__main__":
    success = run_integration_tests()
    sys.exit(0 if success else 1)
