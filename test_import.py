#!/usr/bin/env python3
"""
Test script to isolate the pythonosc import issue
"""

print("Testing imports...")

try:
    print("1. Testing pythonosc import...")
    import pythonosc
    print("   ✅ pythonosc imported successfully")
except ImportError as e:
    print(f"   ❌ pythonosc import failed: {e}")

try:
    print("2. Testing pythonosc.udp_client import...")
    from pythonosc.udp_client import SimpleUDPClient
    print("   ✅ SimpleUDPClient imported successfully")
except ImportError as e:
    print(f"   ❌ SimpleUDPClient import failed: {e}")

try:
    print("3. Testing lightweight_osc import...")
    from lightweight_osc import LightweightOSC
    print("   ✅ LightweightOSC imported successfully")
except ImportError as e:
    print(f"   ❌ LightweightOSC import failed: {e}")

try:
    print("4. Testing OSC initialization...")
    osc = LightweightOSC("127.0.0.1", 8000, "/test")
    success = osc.initialize()
    print(f"   ✅ OSC initialization: {success}")
    osc.close()
except Exception as e:
    print(f"   ❌ OSC initialization failed: {e}")

print("Import test completed.")
