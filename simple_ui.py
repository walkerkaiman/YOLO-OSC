#!/usr/bin/env python3
"""
Simple UI for YOLO-OSC System
Tkinter-based interface for managing object classes and system settings.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import threading
import time
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class YOLOOSCUI:
    """Simple Tkinter UI for YOLO-OSC system."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("YOLO-OSC System Control")
        self.root.geometry("800x600")
        self.root.configure(bg='#2b2b2b')
        
        # Configuration
        self.config_file = "lightweight_config.json"
        self.config = self.load_config()
        
        # System state
        self.is_running = False
        self.system_thread = None
        
        # Available classes
        self.available_classes = [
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
        
        self.setup_ui()
        self.load_config_to_ui()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file."""
        default_config = {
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
                "filter_classes": [],
                "exclude_classes": []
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
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                # Merge with defaults
                self.merge_configs(default_config, loaded_config)
            else:
                self.save_config(default_config)
        except Exception as e:
            logger.error(f"Error loading config: {e}")
        
        return default_config
    
    def merge_configs(self, default: Dict, loaded: Dict):
        """Recursively merge loaded config with defaults."""
        for key, value in loaded.items():
            if key in default:
                if isinstance(value, dict) and isinstance(default[key], dict):
                    self.merge_configs(default[key], value)
                else:
                    default[key] = value
    
    def save_config(self, config: Dict[str, Any] = None):
        """Save configuration to file."""
        if config is None:
            config = self.config
        
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            logger.info(f"Configuration saved to {self.config_file}")
        except Exception as e:
            logger.error(f"Error saving config: {e}")
            messagebox.showerror("Error", f"Failed to save configuration: {e}")
    
    def setup_ui(self):
        """Setup the user interface."""
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook', background='#2b2b2b')
        style.configure('TNotebook.Tab', background='#3b3b3b', foreground='white')
        style.configure('TFrame', background='#2b2b2b')
        style.configure('TLabel', background='#2b2b2b', foreground='white')
        style.configure('TButton', background='#4b4b4b', foreground='white')
        
        # Main notebook
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Object Classes Tab
        self.setup_classes_tab(notebook)
        
        # Camera Settings Tab
        self.setup_camera_tab(notebook)
        
        # YOLO Settings Tab
        self.setup_yolo_tab(notebook)
        
        # OSC Settings Tab
        self.setup_osc_tab(notebook)
        
        # Control Tab
        self.setup_control_tab(notebook)
    
    def setup_classes_tab(self, notebook):
        """Setup the object classes management tab."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Object Classes")
        
        # Title
        title_label = ttk.Label(frame, text="Object Class Management", font=('Arial', 16, 'bold'))
        title_label.pack(pady=10)
        
        # Description
        desc_label = ttk.Label(frame, text="Select which objects YOLO should detect")
        desc_label.pack(pady=5)
        
        # Main content frame
        content_frame = ttk.Frame(frame)
        content_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Left side - Available classes
        left_frame = ttk.LabelFrame(content_frame, text="Available Classes")
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Search box
        search_frame = ttk.Frame(left_frame)
        search_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(search_frame, text="Search:").pack(side='left')
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_classes)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side='left', fill='x', expand=True, padx=(5, 0))
        
        # Available classes listbox
        listbox_frame = ttk.Frame(left_frame)
        listbox_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.available_listbox = tk.Listbox(listbox_frame, selectmode='multiple', bg='#3b3b3b', fg='white')
        scrollbar1 = ttk.Scrollbar(listbox_frame, orient='vertical', command=self.available_listbox.yview)
        self.available_listbox.configure(yscrollcommand=scrollbar1.set)
        
        self.available_listbox.pack(side='left', fill='both', expand=True)
        scrollbar1.pack(side='right', fill='y')
        
        # Right side - Selected classes
        right_frame = ttk.LabelFrame(content_frame, text="Selected Classes")
        right_frame.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        # Filter mode selection
        mode_frame = ttk.Frame(right_frame)
        mode_frame.pack(fill='x', padx=10, pady=5)
        
        self.filter_mode = tk.StringVar(value="all")
        ttk.Radiobutton(mode_frame, text="Detect All Classes", variable=self.filter_mode, 
                       value="all", command=self.update_filter_mode).pack(anchor='w')
        ttk.Radiobutton(mode_frame, text="Detect Only Selected", variable=self.filter_mode, 
                       value="filter", command=self.update_filter_mode).pack(anchor='w')
        ttk.Radiobutton(mode_frame, text="Exclude Selected", variable=self.filter_mode, 
                       value="exclude", command=self.update_filter_mode).pack(anchor='w')
        
        # Selected classes listbox
        selected_frame = ttk.Frame(right_frame)
        selected_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.selected_listbox = tk.Listbox(selected_frame, bg='#3b3b3b', fg='white')
        scrollbar2 = ttk.Scrollbar(selected_frame, orient='vertical', command=self.selected_listbox.yview)
        self.selected_listbox.configure(yscrollcommand=scrollbar2.set)
        
        self.selected_listbox.pack(side='left', fill='both', expand=True)
        scrollbar2.pack(side='right', fill='y')
        
        # Control buttons
        button_frame = ttk.Frame(right_frame)
        button_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(button_frame, text="Add Selected", command=self.add_selected_classes).pack(side='left', padx=(0, 5))
        ttk.Button(button_frame, text="Remove Selected", command=self.remove_selected_classes).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Clear All", command=self.clear_selected_classes).pack(side='left', padx=5)
        
        # Populate available classes
        self.populate_available_classes()
    
    def setup_camera_tab(self, notebook):
        """Setup the camera settings tab."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Camera")
        
        title_label = ttk.Label(frame, text="Camera Settings", font=('Arial', 16, 'bold'))
        title_label.pack(pady=10)
        
        # Camera settings
        settings_frame = ttk.Frame(frame)
        settings_frame.pack(fill='x', padx=20, pady=10)
        
        # Device ID
        device_frame = ttk.Frame(settings_frame)
        device_frame.pack(fill='x', pady=5)
        ttk.Label(device_frame, text="Camera Device ID:").pack(side='left')
        self.camera_device_var = tk.StringVar()
        ttk.Entry(device_frame, textvariable=self.camera_device_var, width=10).pack(side='right')
        
        # Resolution
        res_frame = ttk.Frame(settings_frame)
        res_frame.pack(fill='x', pady=5)
        ttk.Label(res_frame, text="Resolution:").pack(side='left')
        self.camera_resolution_var = tk.StringVar()
        resolution_combo = ttk.Combobox(res_frame, textvariable=self.camera_resolution_var, 
                                       values=["640x480", "1280x720", "1920x1080"], width=15)
        resolution_combo.pack(side='right')
        
        # FPS
        fps_frame = ttk.Frame(settings_frame)
        fps_frame.pack(fill='x', pady=5)
        ttk.Label(fps_frame, text="FPS:").pack(side='left')
        self.camera_fps_var = tk.StringVar()
        ttk.Entry(fps_frame, textvariable=self.camera_fps_var, width=10).pack(side='right')
    
    def setup_yolo_tab(self, notebook):
        """Setup the YOLO settings tab."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="YOLO")
        
        title_label = ttk.Label(frame, text="YOLO Settings", font=('Arial', 16, 'bold'))
        title_label.pack(pady=10)
        
        # YOLO settings
        settings_frame = ttk.Frame(frame)
        settings_frame.pack(fill='x', padx=20, pady=10)
        
        # Model path
        model_frame = ttk.Frame(settings_frame)
        model_frame.pack(fill='x', pady=5)
        ttk.Label(model_frame, text="Model Path:").pack(side='left')
        self.model_path_var = tk.StringVar()
        ttk.Entry(model_frame, textvariable=self.model_path_var).pack(side='left', fill='x', expand=True, padx=(5, 5))
        ttk.Button(model_frame, text="Browse", command=self.browse_model).pack(side='right')
        
        # Confidence threshold
        conf_frame = ttk.Frame(settings_frame)
        conf_frame.pack(fill='x', pady=5)
        ttk.Label(conf_frame, text="Confidence Threshold:").pack(side='left')
        self.confidence_var = tk.StringVar()
        confidence_scale = ttk.Scale(conf_frame, from_=0.1, to=1.0, variable=self.confidence_var, orient='horizontal')
        confidence_scale.pack(side='right', fill='x', expand=True, padx=(5, 0))
        
        # Detection FPS
        det_fps_frame = ttk.Frame(settings_frame)
        det_fps_frame.pack(fill='x', pady=5)
        ttk.Label(det_fps_frame, text="Detection FPS:").pack(side='left')
        self.detection_fps_var = tk.StringVar()
        ttk.Entry(det_fps_frame, textvariable=self.detection_fps_var, width=10).pack(side='right')
    
    def setup_osc_tab(self, notebook):
        """Setup the OSC settings tab."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="OSC")
        
        title_label = ttk.Label(frame, text="OSC Settings", font=('Arial', 16, 'bold'))
        title_label.pack(pady=10)
        
        # OSC settings
        settings_frame = ttk.Frame(frame)
        settings_frame.pack(fill='x', padx=20, pady=10)
        
        # Host
        host_frame = ttk.Frame(settings_frame)
        host_frame.pack(fill='x', pady=5)
        ttk.Label(host_frame, text="Host:").pack(side='left')
        self.osc_host_var = tk.StringVar()
        ttk.Entry(host_frame, textvariable=self.osc_host_var).pack(side='right')
        
        # Port
        port_frame = ttk.Frame(settings_frame)
        port_frame.pack(fill='x', pady=5)
        ttk.Label(port_frame, text="Port:").pack(side='left')
        self.osc_port_var = tk.StringVar()
        ttk.Entry(port_frame, textvariable=self.osc_port_var, width=10).pack(side='right')
        
        # Path
        path_frame = ttk.Frame(settings_frame)
        path_frame.pack(fill='x', pady=5)
        ttk.Label(path_frame, text="Path:").pack(side='left')
        self.osc_path_var = tk.StringVar()
        ttk.Entry(path_frame, textvariable=self.osc_path_var).pack(side='right')
    
    def setup_control_tab(self, notebook):
        """Setup the control tab."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Control")
        
        title_label = ttk.Label(frame, text="System Control", font=('Arial', 16, 'bold'))
        title_label.pack(pady=10)
        
        # Status
        status_frame = ttk.LabelFrame(frame, text="System Status")
        status_frame.pack(fill='x', padx=20, pady=10)
        
        self.status_label = ttk.Label(status_frame, text="Stopped", font=('Arial', 12, 'bold'))
        self.status_label.pack(pady=10)
        
        # Control buttons
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=20)
        
        self.start_button = ttk.Button(button_frame, text="Start System", command=self.start_system)
        self.start_button.pack(side='left', padx=10)
        
        self.stop_button = ttk.Button(button_frame, text="Stop System", command=self.stop_system, state='disabled')
        self.stop_button.pack(side='left', padx=10)
        
        ttk.Button(button_frame, text="Save Config", command=self.save_config_from_ui).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Load Config", command=self.load_config_to_ui).pack(side='left', padx=10)
        
        # Detection Display
        detection_frame = ttk.LabelFrame(frame, text="Current Detections")
        detection_frame.pack(fill='x', padx=20, pady=10)
        
        self.detection_text = tk.Text(detection_frame, height=6, bg='#3b3b3b', fg='white', 
                                    font=('Arial', 10), wrap='word')
        detection_scrollbar = ttk.Scrollbar(detection_frame, orient='vertical', command=self.detection_text.yview)
        self.detection_text.configure(yscrollcommand=detection_scrollbar.set)
        
        self.detection_text.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        detection_scrollbar.pack(side='right', fill='y', pady=10)
        
        # Initialize detection display
        self.detection_text.insert('1.0', "No Objects Detected")
        self.detection_text.config(state='disabled')
        
        # Detection tracking
        self.current_detections = {}
        
        # Log area
        log_frame = ttk.LabelFrame(frame, text="System Log")
        log_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.log_text = tk.Text(log_frame, height=10, bg='#3b3b3b', fg='white')
        log_scrollbar = ttk.Scrollbar(log_frame, orient='vertical', command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
        self.log_text.pack(side='left', fill='both', expand=True)
        log_scrollbar.pack(side='right', fill='y')
    
    def populate_available_classes(self):
        """Populate the available classes listbox."""
        self.available_listbox.delete(0, tk.END)
        for class_name in self.available_classes:
            self.available_listbox.insert(tk.END, class_name)
    
    def filter_classes(self, *args):
        """Filter available classes based on search term."""
        search_term = self.search_var.get().lower()
        self.available_listbox.delete(0, tk.END)
        
        for class_name in self.available_classes:
            if search_term in class_name.lower():
                self.available_listbox.insert(tk.END, class_name)
    
    def add_selected_classes(self):
        """Add selected classes from available to selected."""
        selected_indices = self.available_listbox.curselection()
        for index in selected_indices:
            class_name = self.available_listbox.get(index)
            if class_name not in self.selected_listbox.get(0, tk.END):
                self.selected_listbox.insert(tk.END, class_name)
    
    def remove_selected_classes(self):
        """Remove selected classes from selected list."""
        selected_indices = self.selected_listbox.curselection()
        for index in reversed(selected_indices):
            self.selected_listbox.delete(index)
    
    def clear_selected_classes(self):
        """Clear all selected classes."""
        self.selected_listbox.delete(0, tk.END)
    
    def update_filter_mode(self):
        """Update the filter mode based on radio button selection."""
        # This will be used when saving config
        pass
    
    def update_detection_display(self, detections):
        """Update the detection display with current detections."""
        if not hasattr(self, 'detection_text'):
            return
            
        # Count detections by class
        detection_counts = {}
        for detection in detections:
            class_name = detection['class_name']
            detection_counts[class_name] = detection_counts.get(class_name, 0) + 1
        
        # Update the display
        self.detection_text.config(state='normal')
        self.detection_text.delete('1.0', tk.END)
        
        if not detection_counts:
            self.detection_text.insert('1.0', "No Objects Detected")
        else:
            # Sort by class name for consistent display
            sorted_classes = sorted(detection_counts.items())
            display_text = "Detected Objects:\n\n"
            
            for class_name, count in sorted_classes:
                if count == 1:
                    display_text += f"• {class_name}\n"
                else:
                    display_text += f"• {class_name} (x{count})\n"
            
            self.detection_text.insert('1.0', display_text.strip())
        
        self.detection_text.config(state='disabled')
    
    def browse_model(self):
        """Browse for model file."""
        filename = filedialog.askopenfilename(
            title="Select YOLO Model",
            filetypes=[("PyTorch models", "*.pt"), ("ONNX models", "*.onnx"), ("All files", "*.*")]
        )
        if filename:
            self.model_path_var.set(filename)
    
    def load_config_to_ui(self):
        """Load configuration from file to UI."""
        self.config = self.load_config()
        
        # Camera settings
        camera_config = self.config.get("camera", {})
        self.camera_device_var.set(camera_config.get("device_id", 0))
        width = camera_config.get("width", 640)
        height = camera_config.get("height", 480)
        self.camera_resolution_var.set(f"{width}x{height}")
        self.camera_fps_var.set(camera_config.get("fps", 30))
        
        # YOLO settings
        yolo_config = self.config.get("yolo", {})
        self.model_path_var.set(yolo_config.get("model_path", "models/yolov8n.pt"))
        self.confidence_var.set(yolo_config.get("confidence_threshold", 0.5))
        self.detection_fps_var.set(yolo_config.get("detection_fps", 10))
        
        # OSC settings
        osc_config = self.config.get("osc", {})
        self.osc_host_var.set(osc_config.get("host", "127.0.0.1"))
        self.osc_port_var.set(osc_config.get("port", 8000))
        self.osc_path_var.set(osc_config.get("path", "/yolo/detections"))
        
        # Object classes
        filter_classes = yolo_config.get("filter_classes", [])
        exclude_classes = yolo_config.get("exclude_classes", [])
        
        self.selected_listbox.delete(0, tk.END)
        if filter_classes:
            self.filter_mode.set("filter")
            for class_name in filter_classes:
                self.selected_listbox.insert(tk.END, class_name)
        elif exclude_classes:
            self.filter_mode.set("exclude")
            for class_name in exclude_classes:
                self.selected_listbox.insert(tk.END, class_name)
        else:
            self.filter_mode.set("all")
        
        self.log_message("Configuration loaded from file")
    
    def save_config_from_ui(self):
        """Save configuration from UI to file."""
        # Camera settings
        device_id = int(self.camera_device_var.get() or 0)
        resolution = self.camera_resolution_var.get().split('x')
        width = int(resolution[0]) if len(resolution) > 0 else 640
        height = int(resolution[1]) if len(resolution) > 1 else 480
        fps = int(self.camera_fps_var.get() or 30)
        
        self.config["camera"] = {
            "device_id": device_id,
            "width": width,
            "height": height,
            "fps": fps
        }
        
        # YOLO settings
        model_path = self.model_path_var.get() or "models/yolov8n.pt"
        confidence = float(self.confidence_var.get() or 0.5)
        detection_fps = int(self.detection_fps_var.get() or 10)
        
        # Object classes
        selected_classes = list(self.selected_listbox.get(0, tk.END))
        filter_mode = self.filter_mode.get()
        
        if filter_mode == "filter":
            filter_classes = selected_classes
            exclude_classes = []
        elif filter_mode == "exclude":
            filter_classes = []
            exclude_classes = selected_classes
        else:  # all
            filter_classes = []
            exclude_classes = []
        
        self.config["yolo"] = {
            "model_path": model_path,
            "confidence_threshold": confidence,
            "detection_fps": detection_fps,
            "filter_classes": filter_classes,
            "exclude_classes": exclude_classes
        }
        
        # OSC settings
        host = self.osc_host_var.get() or "127.0.0.1"
        port = int(self.osc_port_var.get() or 8000)
        path = self.osc_path_var.get() or "/yolo/detections"
        
        self.config["osc"] = {
            "host": host,
            "port": port,
            "path": path
        }
        
        self.save_config()
        self.log_message("Configuration saved to file")
        messagebox.showinfo("Success", "Configuration saved successfully!")
    
    def start_system(self):
        """Start the YOLO-OSC system."""
        if self.is_running:
            return
        
        # Save current config
        self.save_config_from_ui()
        
        self.is_running = True
        self.status_label.config(text="Running", foreground='green')
        self.start_button.config(state='disabled')
        self.stop_button.config(state='normal')
        
        # Start system in separate thread
        self.system_thread = threading.Thread(target=self.run_system, daemon=True)
        self.system_thread.start()
        
        self.log_message("System started")
    
    def stop_system(self):
        """Stop the YOLO-OSC system."""
        if not self.is_running:
            return
        
        self.is_running = False
        self.status_label.config(text="Stopped", foreground='red')
        self.start_button.config(state='normal')
        self.stop_button.config(state='disabled')
        
        self.log_message("System stopped")
    
    def run_system(self):
        """Run the YOLO-OSC system (in separate thread)."""
        try:
            # Import and run the lightweight system
            from lightweight_camera import LightweightCamera
            from lightweight_yolo import LightweightYOLO
            from lightweight_osc import LightweightOSC
            
            # Get configuration
            camera_config = self.config["camera"]
            yolo_config = self.config["yolo"]
            osc_config = self.config["osc"]
            
            # Initialize components
            self.log_message("Initializing camera...")
            camera = LightweightCamera(
                camera_config["device_id"],
                camera_config["width"],
                camera_config["height"],
                camera_config["fps"]
            )
            if not camera.initialize():
                self.log_message("Failed to initialize camera", "ERROR")
                return
            
            self.log_message("Initializing YOLO...")
            yolo = LightweightYOLO(
                yolo_config["model_path"],
                yolo_config["confidence_threshold"],
                yolo_config["filter_classes"],
                yolo_config["exclude_classes"]
            )
            if not yolo.initialize():
                self.log_message("Failed to initialize YOLO", "ERROR")
                camera.release()
                return
            
            self.log_message("Initializing OSC...")
            osc = LightweightOSC(osc_config["host"], osc_config["port"], osc_config["path"])
            if not osc.initialize():
                self.log_message("Failed to initialize OSC", "ERROR")
                camera.release()
                return
            
            self.log_message("All components initialized successfully!")
            
            # Main loop
            frame_count = 0
            # Calculate detection interval, ensuring we don't divide by zero
            detection_fps = max(1, yolo_config["detection_fps"])  # Ensure at least 1 FPS
            detection_interval = max(1, camera_config["fps"] // detection_fps)  # Ensure at least 1 frame
            last_detection_time = 0
            
            while self.is_running:
                # Get frame from camera
                frame = camera.get_frame()
                if frame is None:
                    continue
                
                frame_count += 1
                
                # Run detection periodically
                current_time = time.time()
                if frame_count % detection_interval == 0 or (current_time - last_detection_time) >= (1.0 / detection_fps):
                    detections = yolo.detect(frame)
                    last_detection_time = current_time
                    
                    # Update detection display
                    self.root.after(0, lambda: self.update_detection_display(detections))
                    
                    # Send detections via OSC (only when objects are detected)
                    if detections:
                        osc.send_detections(detections, frame_count)
                        self.log_message(f"Frame {frame_count}: {len(detections)} detections")
                
                time.sleep(0.01)  # Small delay to prevent high CPU usage
            
            # Cleanup
            camera.release()
            osc.close()
            self.log_message("System cleanup completed")
            
        except Exception as e:
            self.log_message(f"Error in system: {e}", "ERROR")
            self.stop_system()
    
    def log_message(self, message: str, level: str = "INFO"):
        """Add a message to the log."""
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
        # Limit log size
        lines = self.log_text.get("1.0", tk.END).split('\n')
        if len(lines) > 100:
            self.log_text.delete("1.0", f"{len(lines)-100}.0")
    
    def run(self):
        """Run the UI."""
        self.root.mainloop()

def main():
    """Main entry point for the UI."""
    try:
        app = YOLOOSCUI()
        app.run()
    except Exception as e:
        print(f"Error starting UI: {e}")
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
