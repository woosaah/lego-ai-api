#!/usr/bin/env python3
"""
Startup validation script for LEGO Vision API

Checks:
1. Python version
2. Required packages installed
3. Environment configuration
4. Ollama connectivity
5. LLaVA model availability
"""

import sys
import os
from pathlib import Path

# Color codes for terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"


def check_mark(passed: bool) -> str:
    """Return checkmark or X based on status"""
    return f"{GREEN}✓{RESET}" if passed else f"{RED}✗{RESET}"


def check_python_version():
    """Check Python version >= 3.11"""
    print("Checking Python version...", end=" ")
    version = sys.version_info
    if version >= (3, 11):
        print(f"{check_mark(True)} Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"{check_mark(False)} Python {version.major}.{version.minor} (requires 3.11+)")
        return False


def check_packages():
    """Check if required packages are installed"""
    print("\nChecking required packages...")
    packages = [
        "fastapi",
        "uvicorn",
        "httpx",
        "PIL",
        "pydantic",
        "pydantic_settings",
        "dotenv",
        "slowapi",
    ]

    all_ok = True
    for package in packages:
        try:
            if package == "PIL":
                __import__("PIL")
            elif package == "dotenv":
                __import__("dotenv")
            else:
                __import__(package)
            print(f"  {check_mark(True)} {package}")
        except ImportError:
            print(f"  {check_mark(False)} {package} - NOT INSTALLED")
            all_ok = False

    return all_ok


def check_env_file():
    """Check if .env file exists"""
    print("\nChecking environment configuration...", end=" ")
    env_path = Path(".env")
    if env_path.exists():
        print(f"{check_mark(True)} .env file found")
        return True
    else:
        print(f"{check_mark(False)} .env file not found")
        print(f"  {YELLOW}ℹ{RESET} Run: cp .env.example .env")
        return False


def check_ollama():
    """Check Ollama connectivity"""
    print("\nChecking Ollama connectivity...", end=" ")

    try:
        from dotenv import load_dotenv
        import httpx

        load_dotenv()
        ollama_url = os.getenv("OLLAMA_BASE_URL", "http://192.168.1.243:11434")

        with httpx.Client(timeout=5.0) as client:
            response = client.get(f"{ollama_url}/api/tags")
            if response.status_code == 200:
                print(f"{check_mark(True)} Connected to {ollama_url}")
                return True, response.json()
            else:
                print(f"{check_mark(False)} HTTP {response.status_code}")
                return False, None
    except Exception as e:
        print(f"{check_mark(False)} {str(e)}")
        return False, None


def check_llava_model(ollama_data):
    """Check if LLaVA model is available"""
    print("Checking LLaVA model...", end=" ")

    if not ollama_data:
        print(f"{check_mark(False)} Cannot check (Ollama not connected)")
        return False

    try:
        from dotenv import load_dotenv

        load_dotenv()
        required_model = os.getenv("OLLAMA_MODEL", "llava")

        models = [m["name"] for m in ollama_data.get("models", [])]
        model_found = any(required_model in m for m in models)

        if model_found:
            print(f"{check_mark(True)} {required_model} is available")
            return True
        else:
            print(f"{check_mark(False)} {required_model} not found")
            print(f"  {YELLOW}ℹ{RESET} Run: ollama pull {required_model}")
            print(f"  Available models: {', '.join(models) if models else 'none'}")
            return False
    except Exception as e:
        print(f"{check_mark(False)} {str(e)}")
        return False


def check_log_directory():
    """Check if log directory is writable"""
    print("\nChecking log directory...", end=" ")

    try:
        from dotenv import load_dotenv

        load_dotenv()
        log_file = os.getenv("LOG_FILE", "lego_vision.log")
        log_dir = Path(log_file).parent

        if log_dir != Path("."):
            log_dir.mkdir(parents=True, exist_ok=True)

        # Test write
        test_file = log_dir / ".write_test"
        test_file.write_text("test")
        test_file.unlink()

        print(f"{check_mark(True)} Log directory writable")
        return True
    except Exception as e:
        print(f"{check_mark(False)} {str(e)}")
        return False


def main():
    """Run all validation checks"""
    print("=" * 50)
    print("LEGO Vision API - Setup Validation")
    print("=" * 50)

    checks = []

    # Run checks
    checks.append(("Python Version", check_python_version()))
    checks.append(("Required Packages", check_packages()))
    checks.append(("Environment File", check_env_file()))

    ollama_ok, ollama_data = check_ollama()
    checks.append(("Ollama Connection", ollama_ok))

    if ollama_ok:
        checks.append(("LLaVA Model", check_llava_model(ollama_data)))

    checks.append(("Log Directory", check_log_directory()))

    # Summary
    print("\n" + "=" * 50)
    print("Summary")
    print("=" * 50)

    passed = sum(1 for _, status in checks if status)
    total = len(checks)

    for name, status in checks:
        print(f"{check_mark(status)} {name}")

    print(f"\n{passed}/{total} checks passed")

    if passed == total:
        print(f"\n{GREEN}✓ All checks passed! Ready to start the API.{RESET}")
        print(f"\nRun: python -m app.main")
        return 0
    else:
        print(f"\n{YELLOW}⚠ Some checks failed. Please fix the issues above.{RESET}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
