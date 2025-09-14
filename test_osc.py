#!/usr/bin/env python3
"""
Simple OSC Test Script
Tests OSC message sending to verify connectivity.
"""

import socket
import json
import time
import logging
from pythonosc.udp_client import SimpleUDPClient

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_osc_connection(host="192.168.4.21", port=8000, path="/detections"):
    """Test OSC connection by sending test messages."""
    
    try:
        # Create OSC client
        client = SimpleUDPClient(host, port)
        logger.info(f"Testing OSC connection to {host}:{port} @ {path}")
        
        # Test message 1: Bowl detection
        test_message_1 = {
            "class_name": "bowl",
            "center_x": 0.5,
            "center_y": 0.3,
            "width": 0.1,
            "height": 0.08
        }
        
        json_data = json.dumps(test_message_1)
        client.send_message(path, json_data)
        logger.info(f"Sent test message 1 to {path}: {json_data}")
        
        time.sleep(1)
        
        # Test message 2: Fork detection
        test_message_2 = {
            "class_name": "fork",
            "center_x": 0.7,
            "center_y": 0.6,
            "width": 0.05,
            "height": 0.2
        }
        
        json_data = json.dumps(test_message_2)
        client.send_message(path, json_data)
        logger.info(f"Sent test message 2 to {path}: {json_data}")
        
        time.sleep(1)
        
        # Test message 3: Knife detection
        test_message_3 = {
            "class_name": "knife",
            "center_x": 0.3,
            "center_y": 0.4,
            "width": 0.03,
            "height": 0.15
        }
        
        json_data = json.dumps(test_message_3)
        client.send_message(path, json_data)
        logger.info(f"Sent test message 3 to {path}: {json_data}")
        
        logger.info("OSC test completed successfully")
        return True
        
    except Exception as e:
        logger.error(f"OSC test failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("OSC Connection Test")
    print("=" * 50)
    
    # Test with your configured host and path
    success = test_osc_connection("192.168.4.21", 8000, "/detections")
    
    if success:
        print("✅ OSC test completed - check your OSC listener for messages")
    else:
        print("❌ OSC test failed - check network connectivity and OSC listener")
