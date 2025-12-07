"""Verify that the project setup is complete."""
import sys
import os
from pathlib import Path

def check_directory(path, name):
    """Check if a directory exists."""
    if Path(path).exists():
        print(f"✓ {name} directory exists")
        return True
    else:
        print(f"✗ {name} directory missing")
        return False

def check_file(path, name):
    """Check if a file exists."""
    if Path(path).exists():
        print(f"✓ {name} exists")
        return True
    else:
        print(f"✗ {name} missing")
        return False

def check_python_package(package_name):
    """Check if a Python package is installed."""
    try:
        __import__(package_name)
        print(f"✓ Python package '{package_name}' installed")
        return True
    except ImportError:
        print(f"✗ Python package '{package_name}' not installed")
        return False

def main():
    print("=" * 60)
    print("Inbox Whisperer - Setup Verification")
    print("=" * 60)
    print()
    
    all_checks = []
    
    print("Checking directory structure...")
    all_checks.append(check_directory("src/backend", "Backend"))
    all_checks.append(check_directory("src/frontend", "Frontend"))
    all_checks.append(check_directory("config", "Config"))
    all_checks.append(check_directory("digest", "Digest"))
    all_checks.append(check_directory("tests", "Tests"))
    all_checks.append(check_directory("venv", "Virtual environment"))
    print()
    
    print("Checking configuration files...")
    all_checks.append(check_file("config/config.example.yaml", "Example config"))
    all_checks.append(check_file("requirements.txt", "Requirements file"))
    all_checks.append(check_file(".gitignore", "Gitignore"))
    all_checks.append(check_file("README.md", "README"))
    print()
    
    print("Checking frontend setup...")
    all_checks.append(check_file("src/frontend/package.json", "Frontend package.json"))
    all_checks.append(check_file("src/frontend/tailwind.config.js", "Tailwind config"))
    all_checks.append(check_file("src/frontend/postcss.config.js", "PostCSS config"))
    all_checks.append(check_directory("src/frontend/node_modules", "Node modules"))
    print()
    
    print("Checking Python dependencies...")
    all_checks.append(check_python_package("pydantic"))
    all_checks.append(check_python_package("dotenv"))
    all_checks.append(check_python_package("openai"))
    all_checks.append(check_python_package("telegram"))
    all_checks.append(check_python_package("hypothesis"))
    all_checks.append(check_python_package("yaml"))
    print()
    
    print("=" * 60)
    if all(all_checks):
        print("✓ All checks passed! Setup is complete.")
        print("=" * 60)
        return 0
    else:
        print("✗ Some checks failed. Please review the output above.")
        print("=" * 60)
        return 1

if __name__ == "__main__":
    sys.exit(main())
