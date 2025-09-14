# 🎯 YOLO-OSC System

A simple, fast system for camera capture and YOLO object detection with OSC output. Features both terminal and UI modes with a single entry point.

## 🚀 Quick Start

### Single Command Entry Point
```bash
# Terminal mode (default) - Fast, lightweight
python yolo_osc.py

# Simple UI mode - Tkinter interface for class management
python yolo_osc.py --ui

# Configuration helper - Interactive setup
python yolo_osc.py --config
```

## ✨ Features

### **Multiple Modes**
- 🖥️ **Terminal Mode**: Fast startup (5-15 seconds), minimal dependencies
- 🖱️ **Simple UI Mode**: Tkinter interface for easy class management
- 🔧 **Config Helper**: Interactive configuration tool

### **Core Functionality**
- 🚀 **Real-time camera capture** and object detection
- 🎯 **YOLOv8 integration** with configurable object filtering
- 📡 **OSC protocol** for real-time data transmission
- ⚙️ **Unified configuration** system
- 🔒 **Single-instance management**

## 📦 Installation

### Installation
```bash
pip install -r requirements.txt
```

### Check Dependencies
```bash
python yolo_osc.py --check-deps
```

## 🎮 Modes of Operation

### 1. **Terminal Mode** (Default)
```bash
python yolo_osc.py
```
- **Fast startup** (5-15 seconds)
- **Minimal dependencies** (4 packages)
- **Keyboard controls** (q=quit, s=save, r=reload config)
- **Real-time logging**
- **Perfect for** automation, scripting, headless operation

### 2. **Simple UI Mode**
```bash
python yolo_osc.py --ui
```
- **Tkinter-based interface**
- **Object class management** with search and filtering
- **Real-time system control** (start/stop)
- **Configuration management**
- **System logging display**
- **Perfect for** desktop use, easy class management

### 3. **Configuration Helper**
```bash
python yolo_osc.py --config
```
- **Interactive configuration** tool
- **Class selection** and filtering
- **Settings management**
- **Perfect for** initial setup, configuration changes

## ⚙️ Configuration

### **Unified Configuration File**
All modes use `lightweight_config.json`:

```json
{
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
    "filter_classes": ["person", "car", "bicycle"],
    "exclude_classes": []
  },
  "osc": {
    "host": "127.0.0.1",
    "port": 8000,
    "path": "/yolo/detections"
  }
}
```

### **Object Class Filtering**

**Filter Classes** (detect only these):
```json
"filter_classes": ["person", "car", "bicycle"]
```

**Exclude Classes** (detect everything except these):
```json
"exclude_classes": ["person"]
```

**Detect All Classes**:
```json
"filter_classes": [],
"exclude_classes": []
```

## 🎯 Object Class Management

### **Available Classes** (80 total)
```
person, bicycle, car, motorcycle, airplane, bus, train, truck, boat,
traffic light, fire hydrant, stop sign, parking meter, bench, bird, cat,
dog, horse, sheep, cow, elephant, bear, zebra, giraffe, backpack,
umbrella, handbag, tie, suitcase, frisbee, skis, snowboard, sports ball,
kite, baseball bat, baseball glove, skateboard, surfboard, tennis racket,
bottle, wine glass, cup, fork, knife, spoon, bowl, banana, apple,
sandwich, orange, broccoli, carrot, hot dog, pizza, donut, cake,
chair, couch, potted plant, bed, dining table, toilet, tv, laptop,
mouse, remote, keyboard, cell phone, microwave, oven, toaster, sink,
refrigerator, book, clock, vase, scissors, teddy bear, hair drier, toothbrush
```

### **Class Management in UI Mode**
- **Search and filter** available classes
- **Add/remove** classes with buttons
- **Three modes**: Detect All, Detect Only Selected, Exclude Selected
- **Real-time updates** to configuration

## 📡 OSC Output

### **Message Format**
```json
{
  "frame_id": 123,
  "timestamp": 1234567890.123,
  "detections": [
    {
      "id": 0,
      "class_name": "person",
      "class_id": 0,
      "confidence": 0.85,
      "bbox_px": [100, 200, 150, 300],
      "bbox_norm": [0.1, 0.2, 0.15, 0.3]
    }
  ]
}
```

### **OSC Settings**
- **Host**: IP address (default: 127.0.0.1)
- **Port**: UDP port (default: 8000)
- **Path**: OSC path (default: /yolo/detections)

## 🚀 Performance

### **Startup Times**
- **Terminal Mode**: 5-15 seconds
- **Simple UI Mode**: 10-20 seconds

### **Resource Usage**
- **Terminal Mode**: Low CPU, minimal memory
- **Simple UI Mode**: Low CPU, moderate memory

## 🎮 Controls

### **Terminal Mode**
- **q** - Quit system
- **s** - Save current frame
- **r** - Reload configuration

### **Simple UI Mode**
- **Start/Stop** buttons for system control
- **Class management** with search and selection
- **Real-time configuration** updates
- **System logging** display


## 🔧 Troubleshooting

### **Common Issues**

**Camera not found**:
- Try different `device_id` (0, 1, 2, etc.)
- Close other applications using camera
- Run as administrator

**Slow startup**:
- Use terminal mode for fastest startup
- Check camera availability
- Update drivers

**No detections**:
- Lower `confidence_threshold`
- Check `filter_classes` settings
- Verify model file exists

**OSC not working**:
- Check `host` and `port` settings
- Ensure OSC receiver is running
- Test with simple OSC client

### **Dependency Issues**
```bash
# Check what's missing
python yolo_osc.py --check-deps

# Install minimal set
pip install opencv-python ultralytics torch numpy

# Install full set
pip install -r requirements.txt
```

## 📊 Use Cases

### **Terminal Mode**
- **Automation** and scripting
- **Headless** operation
- **Resource-constrained** systems
- **Quick testing** and prototyping

### **Simple UI Mode**
- **Desktop** applications
- **Easy class management**
- **Local control** and monitoring
- **Configuration** management

## 🏗️ Architecture

### **Unified Entry Point**
- `yolo_osc.py` - Single entry point for all modes
- Consolidates terminal and UI interfaces
- Automatic dependency checking
- Unified configuration system

### **Core Components**
- `lightweight_camera.py` - Fast camera capture
- `lightweight_yolo.py` - YOLO inference with class filtering
- `lightweight_osc.py` - OSC output
- `lightweight_config.py` - Configuration management
- `simple_ui.py` - Tkinter-based UI for class management
- `config_helper.py` - Interactive configuration tool

## 📄 License

This project is open-source. Feel free to modify and distribute according to your needs.

---

**🎯 Simple, Fast, and Easy to Use!**

Choose the mode that fits your needs:
- **Terminal** for speed and automation
- **UI** for ease of use and class management