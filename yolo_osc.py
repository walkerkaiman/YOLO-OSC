#!/usr/bin/env python3
"""
YOLO-OSC Unified System
Single entry point with both terminal and UI modes.
Consolidates all functionality into one program.
"""

import sys
import os
import argparse
import logging
import time
import json
import warnings
from typing import Dict, List, Optional, Any

# Suppress Triton CUDA warnings only if CUDA is actually available
import torch
if torch.cuda.is_available():
    warnings.filterwarnings("ignore", message=".*Failed to find CUDA.*", category=UserWarning)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def print_banner():
    """Print the system banner."""
    print("=" * 60)
    print("🎯 YOLO-OSC Unified System")
    print("=" * 60)
    print("Single entry point for camera capture and YOLO object detection")
    print("with OSC output - Terminal and UI modes available")
    print("=" * 60)

def check_dependencies():
    """Check if required dependencies are available."""
    missing_deps = []
    
    try:
        import cv2
    except ImportError:
        missing_deps.append("opencv-python")
    
    try:
        import ultralytics
    except ImportError:
        missing_deps.append("ultralytics")
    
    try:
        import torch
    except ImportError:
        missing_deps.append("torch")
    
    try:
        import numpy
    except ImportError:
        missing_deps.append("numpy")
    
    if missing_deps:
        print("❌ Missing dependencies:")
        for dep in missing_deps:
            print(f"   - {dep}")
        print("\nInstall with: pip install " + " ".join(missing_deps))
        return False
    
    return True

def run_terminal_mode():
    """Run the system in terminal mode."""
    print("🖥️  Starting Terminal Mode...")
    
    try:
        # Import lightweight components
        import cv2
        from lightweight_camera import LightweightCamera
        from lightweight_yolo import LightweightYOLO
        from lightweight_osc import LightweightOSC
        from lightweight_config import LightweightConfig
        
        # Load configuration
        config = LightweightConfig()
        config.print_config()
        
        # Get configuration values
        camera_config = config.get_camera_config()
        yolo_config = config.get_yolo_config()
        osc_config = config.get_osc_config()
        display_config = config.get_display_config()
        output_config = config.get_output_config()
        
        # Initialize components
        logger.info("Initializing components...")
        
        # Camera
        camera = LightweightCamera(
            camera_config["device_id"],
            camera_config["width"],
            camera_config["height"],
            camera_config["fps"]
        )
        if not camera.initialize():
            logger.error("Failed to initialize camera")
            return False
        
        # YOLO
        yolo = LightweightYOLO(
            yolo_config["model_path"],
            yolo_config["confidence_threshold"],
            config.get_filter_classes(),
            config.get_exclude_classes()
        )
        if not yolo.initialize():
            logger.error("Failed to initialize YOLO")
            camera.release()
            return False
        
        # OSC
        osc = LightweightOSC(osc_config["host"], osc_config["port"], osc_config["path"])
        if not osc.initialize():
            logger.error("Failed to initialize OSC")
            camera.release()
            return False
        
        logger.info("All components initialized successfully!")
        print("🚀 System ready! Press 'q' to quit, 's' to save frame, 'r' to reload config")
        print(f"📹 Camera: {camera_config['width']}x{camera_config['height']} @ {camera_config['fps']} FPS")
        print(f"🤖 Model: {yolo_config['model_path']}")
        print(f"📡 OSC: {osc_config['host']}:{osc_config['port']} @ {osc_config['path']}")
        print("=" * 50)
        
        # Main loop
        frame_count = 0
        # Calculate detection interval, ensuring we don't divide by zero
        detection_fps = max(1, yolo_config["detection_fps"])  # Ensure at least 1 FPS
        detection_interval = max(1, camera_config["fps"] // detection_fps)  # Ensure at least 1 frame
        last_detection_time = 0
        
        try:
            while True:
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
                    
                    # Send detections via OSC (only when objects are detected)
                    if detections:
                        osc.send_detections(detections, frame_count)
                        if output_config["log_detections"]:
                            logger.info(f"Frame {frame_count}: {len(detections)} detections")
                    
                    # Draw detections on frame if enabled
                    if display_config["show_bounding_boxes"]:
                        frame = yolo.draw_detections(frame, detections)
                
                # Display frame
                cv2.imshow(display_config["window_name"], frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    # Save current frame
                    if output_config["save_frames"]:
                        filename = f"frame_{frame_count}.jpg"
                        cv2.imwrite(filename, frame)
                        logger.info(f"Saved frame: {filename}")
                    else:
                        logger.info("Frame saving is disabled in config")
                elif key == ord('r'):
                    # Reload configuration
                    logger.info("Reloading configuration...")
                    config = LightweightConfig()
                    config.print_config()
                    logger.info("Configuration reloaded. Restart the program to apply changes.")
        
        except KeyboardInterrupt:
            logger.info("Interrupted by user")
        
        except Exception as e:
            logger.error(f"Error in main loop: {e}")
        
        finally:
            # Cleanup
            logger.info("Cleaning up...")
            camera.release()
            osc.close()
            cv2.destroyAllWindows()
            logger.info("Cleanup complete")
        
        return True
        
    except ImportError as e:
        logger.error(f"Failed to import lightweight components: {e}")
        logger.error("Make sure all lightweight files are in the same directory")
        return False
    except Exception as e:
        logger.error(f"Error in terminal mode: {e}")
        return False

def run_ui_mode():
    """Run the system in UI mode with simple Tkinter interface."""
    print("🖥️  Starting Simple UI Mode...")
    
    try:
        # Import simple UI
        from simple_ui import main as ui_main
        return ui_main() == 0
        
    except ImportError as e:
        logger.error(f"Failed to import simple UI: {e}")
        logger.error("Make sure simple_ui.py is available")
        return False
    except Exception as e:
        logger.error(f"Error in UI mode: {e}")
        return False


def run_config_helper():
    """Run the configuration helper."""
    print("🔧 Starting Configuration Helper...")
    
    try:
        from config_helper import main as config_main
        config_main()
        return True
    except ImportError as e:
        logger.error(f"Failed to import config helper: {e}")
        logger.error("Make sure config_helper.py is available")
        return False
    except Exception as e:
        logger.error(f"Error in config helper: {e}")
        return False

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="YOLO-OSC Unified System - Camera capture and object detection with OSC output",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python yolo_osc.py                    # Run in terminal mode
  python yolo_osc.py --ui               # Run with simple UI
  python yolo_osc.py --config           # Open configuration helper
  python yolo_osc.py --terminal         # Explicitly run terminal mode
        """
    )
    
    parser.add_argument(
        '--ui', '--interface',
        action='store_true',
        help='Run with simple Tkinter UI interface'
    )
    
    
    parser.add_argument(
        '--terminal', '--term', '--cli',
        action='store_true',
        help='Run in terminal mode (default)'
    )
    
    parser.add_argument(
        '--config', '--configure',
        action='store_true',
        help='Open configuration helper'
    )
    
    parser.add_argument(
        '--check-deps',
        action='store_true',
        help='Check dependencies and exit'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Print banner
    print_banner()
    
    # Check dependencies
    if args.check_deps:
        if check_dependencies():
            print("✅ All dependencies are available")
            return 0
        else:
            return 1
    
    if not check_dependencies():
        return 1
    
    # Determine mode
    if args.config:
        success = run_config_helper()
    elif args.ui:
        success = run_ui_mode()
    else:
        # Default to terminal mode
        success = run_terminal_mode()
    
    if success:
        print("✅ System completed successfully")
        return 0
    else:
        print("❌ System failed")
        return 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        sys.exit(1)
