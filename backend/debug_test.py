#!/usr/bin/env python3
"""Debug test to isolate the issue."""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("🔍 Debugging MisinfoChain initialization...")
print(f"GOOGLE_API_KEY present: {'Yes' if os.getenv('GOOGLE_API_KEY') else 'No'}")
print(f"GOOGLE_CLOUD_PROJECT: {os.getenv('GOOGLE_CLOUD_PROJECT', 'Not set')}")

try:
    print("\n1. Testing basic imports...")
    from src.modules.misinfo_check.chains import MisinfoChain
    print("✅ Import successful")
    
    print("\n2. Testing MisinfoChain initialization...")
    chain = MisinfoChain()
    print("✅ Chain initialized successfully")
    
    print("\n3. Testing simple classification...")
    result = chain.classify_misinformation("This is a simple test message.")
    print("✅ Classification successful")
    print(f"Result: {result}")
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
