#!/usr/bin/env python3
"""
Setup and Installation Script for Android Remote Keyboard Controller
This script handles virtual environment setup and dependency installation.
"""

import subprocess
import sys
import os
import venv
from pathlib import Path

class ProjectSetup:
    def __init__(self):
        self.project_dir = Path.cwd()
        self.venv_dir = self.project_dir / "venv"
        self.requirements_file = self.project_dir / "requirements.txt"

    def create_virtual_environment(self):
        """Create a virtual environment for the project."""
        print("Creating virtual environment...")
        try:
            if self.venv_dir.exists():
                print(f"Virtual environment already exists at {self.venv_dir}")
                return True

            venv.create(self.venv_dir, with_pip=True)
            print(f"✅ Virtual environment created at {self.venv_dir}")
            return True

        except Exception as e:
            print(f"❌ Failed to create virtual environment: {e}")
            return False

    def get_venv_python(self):
        """Get the path to Python executable in virtual environment."""
        if sys.platform == "win32":
            return self.venv_dir / "Scripts" / "python.exe"
        else:
            return self.venv_dir / "bin" / "python"

    def get_venv_pip(self):
        """Get the path to pip executable in virtual environment."""
        if sys.platform == "win32":
            return self.venv_dir / "Scripts" / "pip.exe"
        else:
            return self.venv_dir / "bin" / "pip"

    def install_dependencies(self):
        """Install required dependencies in virtual environment."""
        print("Installing dependencies...")
        try:
            if not self.requirements_file.exists():
                print("❌ requirements.txt not found!")
                return False

            pip_path = self.get_venv_pip()
            cmd = [str(pip_path), "install", "-r", str(self.requirements_file)]

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                print("✅ Dependencies installed successfully")
                return True
            else:
                print(f"❌ Failed to install dependencies: {result.stderr}")
                return False

        except Exception as e:
            print(f"❌ Error installing dependencies: {e}")
            return False

    def create_requirements_file(self):
        """Create requirements.txt if it doesn't exist."""
        if not self.requirements_file.exists():
            print("Creating requirements.txt...")
            requirements_content = """keyboard==0.13.5
pathlib2==2.3.7"""

            try:
                with open(self.requirements_file, 'w') as f:
                    f.write(requirements_content)
                print("✅ requirements.txt created")
                return True
            except Exception as e:
                print(f"❌ Failed to create requirements.txt: {e}")
                return False
        return True

    def check_adb_installation(self):
        """Check if ADB is available."""
        print("Checking ADB installation...")
        try:
            result = subprocess.run(['adb', 'version'], capture_output=True)
            if result.returncode == 0:
                print("✅ ADB is available in PATH")
                return True
        except FileNotFoundError:
            pass

        print("⚠️ ADB not found in PATH")
        print("Please install Android SDK Platform Tools:")
        print("1. Download from: https://developer.android.com/studio/releases/platform-tools")
        print("2. Extract and add to your system PATH")
        print("3. Enable USB Debugging on your Android device")
        return False

    def create_launcher_script(self):
        """Create a launcher script for easy execution."""
        python_path = self.get_venv_python()

        if sys.platform == "win32":
            launcher_path = self.project_dir / "run_keyboard_controller.bat"
            launcher_content = f"""@echo off
echo Starting Android Remote Keyboard Controller...
"{python_path}" android_keyboard_controller.py
pause"""
        else:
            launcher_path = self.project_dir / "run_keyboard_controller.sh"
            launcher_content = f"""#!/bin/bash
echo "Starting Android Remote Keyboard Controller..."
"{python_path}" android_keyboard_controller.py"""

        try:
            with open(launcher_path, 'w') as f:
                f.write(launcher_content)

            if not sys.platform == "win32":
                os.chmod(launcher_path, 0o755)

            print(f"✅ Launcher script created: {launcher_path}")
            return True

        except Exception as e:
            print(f"❌ Failed to create launcher script: {e}")
            return False

    def run_setup(self):
        """Run complete setup process."""
        print("🚀 Android Remote Keyboard Controller Setup")
        print("=" * 50)

        success = True

        # Step 1: Create virtual environment
        if not self.create_virtual_environment():
            success = False

        # Step 2: Create requirements file
        if not self.create_requirements_file():
            success = False

        # Step 3: Install dependencies
        if success and not self.install_dependencies():
            success = False

        # Step 4: Check ADB
        self.check_adb_installation()  # Warning only

        # Step 5: Create launcher
        if success:
            self.create_launcher_script()

        print("\n" + "=" * 50)
        if success:
            print("✅ Setup completed successfully!")
            print("\nNext steps:")
            print("1. Ensure ADB is installed and in your PATH")
            print("2. Enable USB Debugging on your Android device")
            print("3. Connect your Android device via USB")
            print("4. Run the application using:")
            if sys.platform == "win32":
                print("   - Double-click run_keyboard_controller.bat")
                print("   - Or run: venv\\Scripts\\python android_keyboard_controller.py")
            else:
                print("   - ./run_keyboard_controller.sh")
                print("   - Or run: venv/bin/python android_keyboard_controller.py")
        else:
            print("❌ Setup failed! Please check the errors above.")

        return success

def main():
    """Main setup function."""
    setup = ProjectSetup()
    setup.run_setup()

if __name__ == "__main__":
    main()
