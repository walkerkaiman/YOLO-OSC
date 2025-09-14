"""
Lightweight OSC Sender - Minimal implementation
Simple OSC message sending without complex error handling.
"""

import socket
import json
import time
import logging
from typing import List, Dict
from pythonosc.udp_client import SimpleUDPClient

logger = logging.getLogger(__name__)


class LightweightOSC:
    """Minimal OSC sender class."""
    
    def __init__(self, host="127.0.0.1", port=8000, path="/yolo/detections"):
        self.host = host
        self.port = port
        self.path = path
        self.client = None
        
    def initialize(self):
        """Initialize OSC connection - returns True if successful."""
        try:
            self.client = SimpleUDPClient(self.host, self.port)
            logger.info(f"OSC sender ready: {self.host}:{self.port} @ {self.path}")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize OSC: {e}")
            return False
    
    def send_detections(self, detections: List[Dict], frame_id: int = 0):
        """Send detections via OSC - one message per detected object."""
        if not self.client:
            logger.warning("OSC client not initialized")
            return
        
        # Only send messages when objects are detected
        if not detections:
            return
        
        try:
            timestamp = time.time()
            
            # Send individual OSC message for each detection
            for detection in detections:
                # Extract normalized bounding box coordinates
                x_norm, y_norm, w_norm, h_norm = detection['bbox_norm']
                
                # Calculate center position (normalized)
                center_x = x_norm + (w_norm / 2.0)
                center_y = y_norm + (h_norm / 2.0)
                
                # Create OSC message data for this detection
                message_data = {
                    "class_name": detection['class_name'],
                    "center_x": center_x,
                    "center_y": center_y,
                    "width": w_norm,
                    "height": h_norm
                }
                
                # Convert to JSON
                json_data = json.dumps(message_data)
                
                # Send via proper OSC protocol with path as address
                self.client.send_message(self.path, json_data)
                
                # Log the message (debug level to reduce terminal spam)
                logger.debug(f"OSC SENT to {self.path}: {detection['class_name']} at ({center_x:.3f}, {center_y:.3f}) size ({w_norm:.3f}, {h_norm:.3f})")
            
        except Exception as e:
            logger.error(f"Failed to send OSC message: {e}")
    
    def close(self):
        """Close OSC connection."""
        if self.client:
            # SimpleUDPClient doesn't need explicit closing
            self.client = None
            logger.info("OSC connection closed")
