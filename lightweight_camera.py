"""
Lightweight Camera Capture - Minimal implementation for YOLO-OSC
No complex threading, just simple frame capture with basic error handling.
"""

import cv2
import numpy as np
import time
import logging

logger = logging.getLogger(__name__)


class LightweightCamera:
    """Minimal camera capture class - no threading overhead."""
    
    def __init__(self, device_id=0, width=640, height=480, fps=30):
        self.device_id = device_id
        self.width = width
        self.height = height
        self.fps = fps
        self.cap = None
        self.frame_time = 1.0 / fps
        self.last_frame_time = 0
        
    def initialize(self):
        """Initialize camera - returns True if successful."""
        try:
            logger.info(f"Initializing camera {self.device_id}...")
            self.cap = cv2.VideoCapture(self.device_id)
            
            if not self.cap.isOpened():
                logger.error(f"Failed to open camera {self.device_id}")
                return False
            
            # Set properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            self.cap.set(cv2.CAP_PROP_FPS, self.fps)
            
            # Verify settings
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            actual_fps = self.cap.get(cv2.CAP_PROP_FPS)
            
            logger.info(f"Camera ready: {actual_width}x{actual_height} @ {actual_fps:.1f} FPS")
            return True
            
        except Exception as e:
            logger.error(f"Camera initialization failed: {e}")
            return False
    
    def get_frame(self):
        """Get next frame - returns frame or None if failed."""
        try:
            current_time = time.time()
            
            # Simple FPS limiting
            if current_time - self.last_frame_time < self.frame_time:
                return None
                
            ret, frame = self.cap.read()
            if ret and frame is not None:
                self.last_frame_time = current_time
                return frame
            else:
                logger.warning("Failed to read frame")
                return None
                
        except Exception as e:
            logger.error(f"Error getting frame: {e}")
            return None
    
    def release(self):
        """Release camera resources."""
        if self.cap:
            self.cap.release()
            self.cap = None
            logger.info("Camera released")
    
    def is_available(self):
        """Check if camera is available."""
        return self.cap is not None and self.cap.isOpened()
