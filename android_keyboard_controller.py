#!/usr/bin/env python3
"""
Android Remote Keyboard Controller
Educational project for controlling Android device keyboard input via ADB
Author: Educational Project
Version: 1.0
"""

import subprocess
import threading
import time
import logging
import sys
import os
from typing import Optional
import keyboard
import json
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('android_keyboard.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class AndroidKeyboardController:
    """Main controller class for Android remote keyboard functionality."""

    def __init__(self):
        self.is_active = False
        self.adb_path = self._find_adb_path()
        self.device_id = None
        self.toggle_hotkey = 'ctrl+shift+m'
        self.exit_hotkey = 'ctrl+shift+q'
        self.config_file = Path('keyboard_config.json')
        self.special_keys_map = {
            'space': 'KEYCODE_SPACE',
            'enter': 'KEYCODE_ENTER',
            'backspace': 'KEYCODE_DEL',
            'tab': 'KEYCODE_TAB',
            'escape': 'KEYCODE_ESCAPE',
            'delete': 'KEYCODE_FORWARD_DEL',
            'home': 'KEYCODE_HOME',
            'end': 'KEYCODE_MOVE_END',
            'page up': 'KEYCODE_PAGE_UP',
            'page down': 'KEYCODE_PAGE_DOWN',
            'up': 'KEYCODE_DPAD_UP',
            'down': 'KEYCODE_DPAD_DOWN',
            'left': 'KEYCODE_DPAD_LEFT',
            'right': 'KEYCODE_DPAD_RIGHT'
        }
        self.load_config()

    def _find_adb_path(self) -> str:
        """Find ADB executable path."""
        possible_paths = [
            'adb',  # If in PATH
            r'C:\Users\%USERNAME%\AppData\Local\Android\Sdk\platform-tools\adb.exe',
            r'C:\Android\platform-tools\adb.exe',
            '/usr/local/bin/adb',
            '/usr/bin/adb',
            '~/Android/Sdk/platform-tools/adb'
        ]

        for path in possible_paths:
            try:
                expanded_path = os.path.expanduser(os.path.expandvars(path))
                result = subprocess.run([expanded_path, 'version'],
                                      capture_output=True, timeout=5)
                if result.returncode == 0:
                    logger.info(f"Found ADB at: {expanded_path}")
                    return expanded_path
            except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError):
                continue

        raise FileNotFoundError("ADB not found. Please install Android SDK Platform Tools.")

    def load_config(self):
        """Load configuration from file."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.toggle_hotkey = config.get('toggle_hotkey', self.toggle_hotkey)
                    self.exit_hotkey = config.get('exit_hotkey', self.exit_hotkey)
                    self.device_id = config.get('device_id')
                logger.info(f"Configuration loaded from {self.config_file}")
            except Exception as e:
                logger.warning(f"Could not load config: {e}")

    def save_config(self):
        """Save current configuration to file."""
        config = {
            'toggle_hotkey': self.toggle_hotkey,
            'exit_hotkey': self.exit_hotkey,
            'device_id': self.device_id
        }
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            logger.info(f"Configuration saved to {self.config_file}")
        except Exception as e:
            logger.error(f"Could not save config: {e}")

    def check_adb_connection(self) -> bool:
        """Check if ADB is connected to a device."""
        try:
            cmd = [self.adb_path, 'devices']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)

            if result.returncode != 0:
                logger.error(f"ADB command failed: {result.stderr}")
                return False

            devices = []
            for line in result.stdout.strip().split('\n')[1:]:  # Skip header
                if line.strip() and '\tdevice' in line:
                    device_id = line.split('\t')[0]
                    devices.append(device_id)

            if not devices:
                logger.error("No Android devices connected via ADB")
                return False

            if len(devices) == 1:
                self.device_id = devices[0]
                logger.info(f"Connected to device: {self.device_id}")
                return True
            else:
                if not self.device_id or self.device_id not in devices:
                    logger.info(f"Multiple devices found: {devices}")
                    self.device_id = devices[0]  # Use first device
                logger.info(f"Using device: {self.device_id}")
                return True

        except subprocess.TimeoutExpired:
            logger.error("ADB command timed out")
            return False
        except Exception as e:
            logger.error(f"ADB connection check failed: {e}")
            return False

    def send_text_to_android(self, text: str) -> bool:
        """Send text to Android device using ADB."""
        if not text.strip():
            return True

        try:
            # Escape special characters for shell
            escaped_text = text.replace('"', '\\"').replace('\\', '\\\\')

            cmd = [self.adb_path]
            if self.device_id:
                cmd.extend(['-s', self.device_id])
            cmd.extend(['shell', 'input', 'text', f'"{escaped_text}"'])

            result = subprocess.run(cmd, capture_output=True, timeout=5)

            if result.returncode != 0:
                logger.error(f"Failed to send text: {result.stderr.decode()}")
                return False

            return True

        except subprocess.TimeoutExpired:
            logger.error("Text sending timed out")
            return False
        except Exception as e:
            logger.error(f"Error sending text: {e}")
            return False

    def send_keycode_to_android(self, keycode: str) -> bool:
        """Send keycode to Android device using ADB."""
        try:
            cmd = [self.adb_path]
            if self.device_id:
                cmd.extend(['-s', self.device_id])
            cmd.extend(['shell', 'input', 'keyevent', keycode])

            result = subprocess.run(cmd, capture_output=True, timeout=5)

            if result.returncode != 0:
                logger.error(f"Failed to send keycode {keycode}: {result.stderr.decode()}")
                return False

            return True

        except subprocess.TimeoutExpired:
            logger.error(f"Keycode {keycode} sending timed out")
            return False
        except Exception as e:
            logger.error(f"Error sending keycode {keycode}: {e}")
            return False

    def on_key_event(self, event):
        """Handle keyboard events when active."""
        if not self.is_active:
            return

        try:
            if event.event_type == keyboard.KEY_DOWN:
                key_name = event.name.lower()

                # Handle special keys
                if key_name in self.special_keys_map:
                    keycode = self.special_keys_map[key_name]
                    self.send_keycode_to_android(keycode)
                # Handle regular characters
                elif len(key_name) == 1 and key_name.isprintable():
                    self.send_text_to_android(key_name)
                # Handle numbers and symbols
                elif event.name.isdigit() or event.name in '!@#$%^&*()_+-=[]{}|;:,.<>?':
                    self.send_text_to_android(event.name)

        except Exception as e:
            logger.error(f"Error in key event handler: {e}")

    def toggle_active_state(self):
        """Toggle the active state of the keyboard controller."""
        self.is_active = not self.is_active
        state = "ACTIVE" if self.is_active else "INACTIVE"
        logger.info(f"Keyboard controller is now {state}")

        if self.is_active and not self.check_adb_connection():
            self.is_active = False
            logger.error("Failed to connect to Android device. Controller remains inactive.")

    def setup_hotkeys(self):
        """Setup global hotkeys."""
        try:
            keyboard.add_hotkey(self.toggle_hotkey, self.toggle_active_state)
            keyboard.add_hotkey(self.exit_hotkey, self.shutdown)
            logger.info(f"Hotkeys registered: {self.toggle_hotkey} (toggle), {self.exit_hotkey} (exit)")
        except Exception as e:
            logger.error(f"Failed to setup hotkeys: {e}")
            raise

    def shutdown(self):
        """Shutdown the application."""
        logger.info("Shutting down Android Keyboard Controller...")
        self.is_active = False
        self.save_config()
        # Give some time for cleanup
        threading.Timer(1.0, lambda: os._exit(0)).start()

    def run(self):
        """Main run loop."""
        logger.info("Starting Android Keyboard Controller")
        logger.info("=== Educational Project for Android Device Control ===")

        try:
            # Initial ADB check
            if not self.check_adb_connection():
                logger.error("Cannot start: No Android device connected")
                logger.info("Please ensure:")
                logger.info("1. USB Debugging is enabled on your Android device")
                logger.info("2. Device is connected via USB")
                logger.info("3. ADB drivers are installed")
                return

            # Setup hotkeys
            self.setup_hotkeys()

            # Setup keyboard hook
            keyboard.hook(self.on_key_event, suppress=False)

            logger.info(f"Controller ready!")
            logger.info(f"Press {self.toggle_hotkey} to toggle keyboard forwarding")
            logger.info(f"Press {self.exit_hotkey} to exit")
            logger.info("Status: INACTIVE (press toggle hotkey to activate)")

            # Keep the application running
            while True:
                time.sleep(1)

        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
            self.shutdown()
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            self.shutdown()

def main():
    """Main entry point."""
    print("Android Remote Keyboard Controller")
    print("Educational Project - Version 1.0")
    print("-" * 50)

    try:
        controller = AndroidKeyboardController()
        controller.run()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("\nPlease install Android SDK Platform Tools:")
        print("1. Download from: https://developer.android.com/studio/releases/platform-tools")
        print("2. Extract and add to your system PATH")
        print("3. Or place adb.exe in the same directory as this script")
    except Exception as e:
        print(f"Fatal error: {e}")
        logging.error(f"Fatal error: {e}", exc_info=True)

if __name__ == "__main__":
    main()
