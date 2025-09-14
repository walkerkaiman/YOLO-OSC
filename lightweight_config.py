"""
Lightweight Configuration System for YOLO-OSC
Simple JSON-based configuration with object filtering and other settings.
"""

import json
import os
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class LightweightConfig:
    """Simple configuration manager for lightweight YOLO-OSC system."""
    
    def __init__(self, config_file="lightweight_config.json"):
        self.config_file = config_file
        self.config = self._load_default_config()
        self._load_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration."""
        return {
            "camera": {
                "device_id": 0,
                "width": 640,
                "height": 480,
                "fps": 30
            },
            "yolo": {
                "model_path": "models/yolov8n.pt",
                "confidence_threshold": 0.5,
                "detection_fps": 10,
                "filter_classes": [],  # Empty list = detect all classes
                "exclude_classes": []  # Classes to exclude
            },
            "osc": {
                "host": "127.0.0.1",
                "port": 8000,
                "path": "/yolo/detections"
            },
            "display": {
                "show_bounding_boxes": True,
                "show_confidence": True,
                "show_class_names": True,
                "window_name": "YOLO-OSC Lightweight"
            },
            "output": {
                "save_frames": False,
                "save_detections": False,
                "log_detections": True
            }
        }
    
    def _load_config(self):
        """Load configuration from file or create default."""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                
                # Merge with defaults (allows partial configs)
                self._merge_configs(self.config, loaded_config)
                logger.info(f"Configuration loaded from {self.config_file}")
            else:
                self.save_config()
                logger.info(f"Default configuration created: {self.config_file}")
                
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            logger.info("Using default configuration")
    
    def _merge_configs(self, default: Dict, loaded: Dict):
        """Recursively merge loaded config with defaults."""
        for key, value in loaded.items():
            if key in default:
                if isinstance(value, dict) and isinstance(default[key], dict):
                    self._merge_configs(default[key], value)
                else:
                    default[key] = value
    
    def save_config(self):
        """Save current configuration to file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            logger.info(f"Configuration saved to {self.config_file}")
        except Exception as e:
            logger.error(f"Error saving configuration: {e}")
    
    def get_camera_config(self) -> Dict[str, Any]:
        """Get camera configuration."""
        return self.config["camera"]
    
    def get_yolo_config(self) -> Dict[str, Any]:
        """Get YOLO configuration."""
        return self.config["yolo"]
    
    def get_osc_config(self) -> Dict[str, Any]:
        """Get OSC configuration."""
        return self.config["osc"]
    
    def get_display_config(self) -> Dict[str, Any]:
        """Get display configuration."""
        return self.config["display"]
    
    def get_output_config(self) -> Dict[str, Any]:
        """Get output configuration."""
        return self.config["output"]
    
    def get_filter_classes(self) -> List[str]:
        """Get list of classes to filter (detect only these)."""
        return self.config["yolo"]["filter_classes"]
    
    def get_exclude_classes(self) -> List[str]:
        """Get list of classes to exclude."""
        return self.config["yolo"]["exclude_classes"]
    
    def set_filter_classes(self, classes: List[str]):
        """Set classes to filter (detect only these)."""
        self.config["yolo"]["filter_classes"] = classes
        self.save_config()
    
    def set_exclude_classes(self, classes: List[str]):
        """Set classes to exclude."""
        self.config["yolo"]["exclude_classes"] = classes
        self.save_config()
    
    def get_available_classes(self) -> List[str]:
        """Get list of all available YOLO classes."""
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
    
    def print_config(self):
        """Print current configuration."""
        print("Current Configuration:")
        print("=" * 40)
        print(f"Camera: {self.config['camera']['width']}x{self.config['camera']['height']} @ {self.config['camera']['fps']} FPS")
        print(f"YOLO Model: {self.config['yolo']['model_path']}")
        print(f"Confidence: {self.config['yolo']['confidence_threshold']}")
        print(f"Detection FPS: {self.config['yolo']['detection_fps']}")
        
        filter_classes = self.config['yolo']['filter_classes']
        exclude_classes = self.config['yolo']['exclude_classes']
        
        if filter_classes:
            print(f"Filter Classes: {', '.join(filter_classes)}")
        else:
            print("Filter Classes: All classes")
            
        if exclude_classes:
            print(f"Exclude Classes: {', '.join(exclude_classes)}")
        else:
            print("Exclude Classes: None")
            
        print(f"OSC: {self.config['osc']['host']}:{self.config['osc']['port']}")
        print("=" * 40)
