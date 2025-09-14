#!/usr/bin/env python3
"""
Configuration Helper for Lightweight YOLO-OSC System
Interactive tool to manage configuration settings.
"""

import json
import os
from lightweight_config import LightweightConfig

def print_menu():
    """Print the main menu."""
    print("\n" + "=" * 50)
    print("🔧 YOLO-OSC Configuration Helper")
    print("=" * 50)
    print("1. View current configuration")
    print("2. Set object classes to detect (filter)")
    print("3. Set object classes to exclude")
    print("4. View all available object classes")
    print("5. Change camera settings")
    print("6. Change YOLO settings")
    print("7. Change OSC settings")
    print("8. Reset to default configuration")
    print("9. Exit")
    print("=" * 50)

def view_config(config):
    """View current configuration."""
    config.print_config()

def set_filter_classes(config):
    """Set classes to filter (detect only these)."""
    print("\n📋 Available object classes:")
    available_classes = config.get_available_classes()
    
    # Display classes in columns
    for i, class_name in enumerate(available_classes):
        print(f"{i+1:2d}. {class_name:<15}", end="")
        if (i + 1) % 4 == 0:
            print()
    print()
    
    print("\nEnter class names to detect (comma-separated, or 'all' for all classes):")
    print("Example: person,car,bicycle")
    user_input = input("Classes: ").strip()
    
    if user_input.lower() == 'all':
        config.set_filter_classes([])
        print("✅ Set to detect all classes")
    else:
        classes = [c.strip() for c in user_input.split(',') if c.strip()]
        # Validate classes
        valid_classes = []
        for class_name in classes:
            if class_name in available_classes:
                valid_classes.append(class_name)
            else:
                print(f"⚠️  Warning: '{class_name}' is not a valid class name")
        
        if valid_classes:
            config.set_filter_classes(valid_classes)
            print(f"✅ Set to detect: {', '.join(valid_classes)}")
        else:
            print("❌ No valid classes entered")

def set_exclude_classes(config):
    """Set classes to exclude."""
    print("\n📋 Available object classes:")
    available_classes = config.get_available_classes()
    
    # Display classes in columns
    for i, class_name in enumerate(available_classes):
        print(f"{i+1:2d}. {class_name:<15}", end="")
        if (i + 1) % 4 == 0:
            print()
    print()
    
    print("\nEnter class names to exclude (comma-separated, or 'none' for no exclusions):")
    print("Example: person,car")
    user_input = input("Classes to exclude: ").strip()
    
    if user_input.lower() == 'none':
        config.set_exclude_classes([])
        print("✅ No classes excluded")
    else:
        classes = [c.strip() for c in user_input.split(',') if c.strip()]
        # Validate classes
        valid_classes = []
        for class_name in classes:
            if class_name in available_classes:
                valid_classes.append(class_name)
            else:
                print(f"⚠️  Warning: '{class_name}' is not a valid class name")
        
        config.set_exclude_classes(valid_classes)
        if valid_classes:
            print(f"✅ Excluding: {', '.join(valid_classes)}")
        else:
            print("✅ No classes excluded")

def view_available_classes(config):
    """View all available object classes."""
    print("\n📋 All available YOLO object classes:")
    print("=" * 50)
    available_classes = config.get_available_classes()
    
    for i, class_name in enumerate(available_classes, 1):
        print(f"{i:2d}. {class_name}")
    
    print(f"\nTotal: {len(available_classes)} classes")

def change_camera_settings(config):
    """Change camera settings."""
    print("\n📹 Camera Settings")
    print("=" * 30)
    
    current = config.get_camera_config()
    print(f"Current: {current['width']}x{current['height']} @ {current['fps']} FPS (device {current['device_id']})")
    
    try:
        device_id = input(f"Camera device ID (current: {current['device_id']}): ").strip()
        if device_id:
            config.config["camera"]["device_id"] = int(device_id)
        
        width = input(f"Width (current: {current['width']}): ").strip()
        if width:
            config.config["camera"]["width"] = int(width)
        
        height = input(f"Height (current: {current['height']}): ").strip()
        if height:
            config.config["camera"]["height"] = int(height)
        
        fps = input(f"FPS (current: {current['fps']}): ").strip()
        if fps:
            config.config["camera"]["fps"] = int(fps)
        
        config.save_config()
        print("✅ Camera settings updated")
        
    except ValueError:
        print("❌ Invalid input. Please enter numbers only.")

def change_yolo_settings(config):
    """Change YOLO settings."""
    print("\n🤖 YOLO Settings")
    print("=" * 30)
    
    current = config.get_yolo_config()
    print(f"Current: {current['model_path']}, confidence: {current['confidence_threshold']}, detection FPS: {current['detection_fps']}")
    
    try:
        model_path = input(f"Model path (current: {current['model_path']}): ").strip()
        if model_path:
            config.config["yolo"]["model_path"] = model_path
        
        confidence = input(f"Confidence threshold 0.0-1.0 (current: {current['confidence_threshold']}): ").strip()
        if confidence:
            conf_val = float(confidence)
            if 0.0 <= conf_val <= 1.0:
                config.config["yolo"]["confidence_threshold"] = conf_val
            else:
                print("❌ Confidence must be between 0.0 and 1.0")
        
        detection_fps = input(f"Detection FPS (current: {current['detection_fps']}): ").strip()
        if detection_fps:
            config.config["yolo"]["detection_fps"] = int(detection_fps)
        
        config.save_config()
        print("✅ YOLO settings updated")
        
    except ValueError:
        print("❌ Invalid input. Please enter valid numbers.")

def change_osc_settings(config):
    """Change OSC settings."""
    print("\n📡 OSC Settings")
    print("=" * 30)
    
    current = config.get_osc_config()
    print(f"Current: {current['host']}:{current['port']}")
    
    host = input(f"OSC host (current: {current['host']}): ").strip()
    if host:
        config.config["osc"]["host"] = host
    
    port = input(f"OSC port (current: {current['port']}): ").strip()
    if port:
        try:
            config.config["osc"]["port"] = int(port)
        except ValueError:
            print("❌ Invalid port number")
            return
    
    config.save_config()
    print("✅ OSC settings updated")

def reset_config(config):
    """Reset to default configuration."""
    print("\n⚠️  This will reset all settings to defaults!")
    confirm = input("Are you sure? (yes/no): ").strip().lower()
    
    if confirm == 'yes':
        # Remove current config file
        if os.path.exists(config.config_file):
            os.remove(config.config_file)
        
        # Create new config with defaults
        config = LightweightConfig()
        print("✅ Configuration reset to defaults")
    else:
        print("❌ Reset cancelled")

def main():
    """Main configuration helper."""
    config = LightweightConfig()
    
    while True:
        print_menu()
        choice = input("Enter your choice (1-9): ").strip()
        
        if choice == '1':
            view_config(config)
        elif choice == '2':
            set_filter_classes(config)
        elif choice == '3':
            set_exclude_classes(config)
        elif choice == '4':
            view_available_classes(config)
        elif choice == '5':
            change_camera_settings(config)
        elif choice == '6':
            change_yolo_settings(config)
        elif choice == '7':
            change_osc_settings(config)
        elif choice == '8':
            reset_config(config)
        elif choice == '9':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1-9.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
