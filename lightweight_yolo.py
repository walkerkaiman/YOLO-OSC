"""
Lightweight YOLO Inference - Minimal implementation
No complex threading, just simple inference with basic error handling.
"""

import numpy as np
import time
import logging
import warnings
from typing import List, Dict, Optional
from ultralytics import YOLO
import torch

# Suppress Triton CUDA warnings only if CUDA is actually available
if torch.cuda.is_available():
    warnings.filterwarnings("ignore", message=".*Failed to find CUDA.*", category=UserWarning)

logger = logging.getLogger(__name__)


class LightweightYOLO:
    """Minimal YOLO inference class - no threading overhead."""
    
    def __init__(self, model_path="models/yolov8n.pt", confidence=0.5, filter_classes=None, exclude_classes=None):
        self.model_path = model_path
        self.confidence = confidence
        self.filter_classes = filter_classes or []  # Classes to include (empty = all)
        self.exclude_classes = exclude_classes or []  # Classes to exclude
        self.model = None
        self.class_names = []
        self.frame_counter = 0
        self.device = 'cpu'  # Will be set during initialization
        
    def initialize(self):
        """Initialize YOLO model - returns True if successful."""
        try:
            logger.info(f"Loading YOLO model: {self.model_path}")
            
            # Check CUDA availability
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
            logger.info(f"Using device: {self.device}")
            
            # Load model
            self.model = YOLO(self.model_path)
            
            # Move model to GPU if available
            if self.device == 'cuda':
                self.model.to(self.device)
                logger.info("Model moved to GPU")
            else:
                logger.info("Model running on CPU")
            
            # Get class names
            if hasattr(self.model, 'names') and self.model.names:
                self.class_names = list(self.model.names.values())
            else:
                # Fallback to COCO classes
                self.class_names = self._get_coco_classes()
            
            logger.info(f"Model loaded with {len(self.class_names)} classes on {self.device}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            return False
    
    def detect(self, frame):
        """Run detection on frame - returns list of detections."""
        if not self.model:
            return []
        
        try:
            # Run inference with explicit device
            results = self.model(frame, conf=self.confidence, device=self.device, verbose=False)
            
            detections = []
            self.frame_counter += 1
            
            for result in results:
                if result.boxes is not None:
                    boxes = result.boxes
                    for i, box in enumerate(boxes):
                        # Extract detection data
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = float(box.conf[0].cpu().numpy())
                        class_id = int(box.cls[0].cpu().numpy())
                        
                        # Get class name
                        if class_id < len(self.class_names):
                            class_name = self.class_names[class_id]
                        else:
                            class_name = f"class_{class_id}"
                        
                        # Apply class filtering
                        if self.filter_classes and class_name not in self.filter_classes:
                            continue  # Skip this detection
                        
                        if self.exclude_classes and class_name in self.exclude_classes:
                            continue  # Skip this detection
                        
                        # Convert to [x, y, w, h] format
                        x, y = int(x1), int(y1)
                        w, h = int(x2 - x1), int(y2 - y1)
                        
                        # Normalize coordinates
                        img_h, img_w = frame.shape[:2]
                        x_norm = x / img_w
                        y_norm = y / img_h
                        w_norm = w / img_w
                        h_norm = h / img_h
                        
                        detection = {
                            'id': i,
                            'class_name': class_name,
                            'class_id': class_id,
                            'confidence': confidence,
                            'bbox_px': [x, y, w, h],
                            'bbox_norm': [x_norm, y_norm, w_norm, h_norm]
                        }
                        detections.append(detection)
            
            return detections
            
        except Exception as e:
            logger.error(f"Detection error: {e}")
            return []
    
    def draw_detections(self, frame, detections):
        """Draw bounding boxes on frame."""
        result_frame = frame.copy()
        
        for detection in detections:
            x, y, w, h = detection['bbox_px']
            
            # Draw bounding box
            color = self._get_class_color(detection['class_id'])
            cv2.rectangle(result_frame, (x, y), (x + w, y + h), color, 2)
            
            # Draw label
            label = f"{detection['class_name']}: {detection['confidence']:.2f}"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
            cv2.rectangle(result_frame, (x, y - label_size[1] - 10), 
                         (x + label_size[0], y), color, -1)
            cv2.putText(result_frame, label, (x, y - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        return result_frame
    
    def _get_class_color(self, class_id):
        """Get a consistent color for a class ID."""
        colors = [
            (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0),
            (255, 0, 255), (0, 255, 255), (128, 0, 0), (0, 128, 0),
            (0, 0, 128), (128, 128, 0), (128, 0, 128), (0, 128, 128)
        ]
        return colors[class_id % len(colors)]
    
    def _get_coco_classes(self):
        """Get COCO dataset class names."""
        return [
            'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus', 'train', 'truck', 'boat',
            'traffic light', 'fire hydrant', 'stop sign', 'parking meter', 'bench', 'bird', 'cat',
            'dog', 'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra', 'giraffe', 'backpack',
            'umbrella', 'handbag', 'tie', 'suitcase', 'frisbee', 'skis', 'snowboard', 'sports ball',
            'kite', 'baseball bat', 'baseball glove', 'skateboard', 'surfboard', 'tennis racket',
            'bottle', 'wine glass', 'cup', 'fork', 'knife', 'spoon', 'bowl', 'banana', 'apple',
            'sandwich', 'orange', 'broccoli', 'carrot', 'hot dog', 'pizza', 'donut', 'cake',
            'chair', 'couch', 'potted plant', 'bed', 'dining table', 'toilet', 'tv', 'laptop',
            'mouse', 'remote', 'keyboard', 'cell phone', 'microwave', 'oven', 'toaster', 'sink',
            'refrigerator', 'book', 'clock', 'vase', 'scissors', 'teddy bear', 'hair drier', 'toothbrush'
        ]
