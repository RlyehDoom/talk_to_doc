"""Verify installation and system requirements."""

import sys
import subprocess
from pathlib import Path


def check_python_version() -> bool:
    """Check Python version."""
    print("Checking Python version...", end=" ")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 11:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro}")
        print(f"  Required: Python 3.11 or higher")
        return False


def check_ffmpeg() -> bool:
    """Check if FFmpeg is installed."""
    print("Checking FFmpeg...", end=" ")
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            version_line = result.stdout.split("\n")[0]
            print(f"✓ {version_line}")
            return True
        else:
            print("✗ FFmpeg not working correctly")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("✗ FFmpeg not found")
        print("  Install: https://ffmpeg.org/download.html")
        return False


def check_dependencies() -> bool:
    """Check required Python packages."""
    print("\nChecking Python dependencies:")

    required_packages = [
        "whisper",
        "docx",
        "pydantic",
        "structlog",
        "torch",
        "mcp",
    ]

    all_installed = True
    for package in required_packages:
        try:
            if package == "docx":
                __import__("docx")
                print(f"  ✓ python-docx")
            elif package == "whisper":
                __import__("whisper")
                print(f"  ✓ openai-whisper")
            elif package == "mcp":
                __import__("mcp")
                print(f"  ✓ mcp")
            else:
                __import__(package)
                print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} not installed")
            all_installed = False

    return all_installed


def check_project_structure() -> bool:
    """Check project directory structure."""
    print("\nChecking project structure:")

    required_dirs = [
        "src/domain",
        "src/application",
        "src/infrastructure",
        "src/presentation",
        "tests/unit",
        "config",
        "templates",
        "output",
    ]

    all_exist = True
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"  ✓ {dir_path}/")
        else:
            print(f"  ✗ {dir_path}/ missing")
            all_exist = False

    return all_exist


def check_config_files() -> bool:
    """Check configuration files."""
    print("\nChecking configuration files:")

    required_files = [
        "pyproject.toml",
        ".env.example",
        "README.md",
        "config/mcp_config.json",
    ]

    all_exist = True
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            size = path.stat().st_size
            print(f"  ✓ {file_path} ({size} bytes)")
        else:
            print(f"  ✗ {file_path} missing")
            all_exist = False

    # Check .env file
    env_path = Path(".env")
    if env_path.exists():
        print(f"  ✓ .env (configured)")
    else:
        print(f"  ⚠ .env not found (copy from .env.example)")

    return all_exist


def check_imports() -> bool:
    """Check if main modules can be imported."""
    print("\nChecking module imports:")

    modules = [
        "src.domain.entities",
        "src.domain.value_objects",
        "src.application.use_cases",
        "src.infrastructure.transcription",
        "src.infrastructure.document_processing",
        "src.presentation.mcp_server",
    ]

    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print(f"  ✓ {module}")
        except ImportError as e:
            print(f"  ✗ {module}: {e}")
            all_ok = False

    return all_ok


def main() -> None:
    """Run all verification checks."""
    print("=" * 60)
    print("Talk to Doc - Installation Verification")
    print("=" * 60)
    print()

    checks = [
        ("Python version", check_python_version),
        ("FFmpeg", check_ffmpeg),
        ("Dependencies", check_dependencies),
        ("Project structure", check_project_structure),
        ("Configuration files", check_config_files),
        ("Module imports", check_imports),
    ]

    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ Error checking {name}: {e}")
            results.append((name, False))
        print()

    print("=" * 60)
    print("Verification Summary")
    print("=" * 60)

    all_passed = True
    for name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{status}: {name}")
        if not passed:
            all_passed = False

    print()
    if all_passed:
        print("✅ All checks passed! System is ready.")
        print()
        print("Next steps:")
        print("1. Review .env configuration")
        print("2. Run the MCP server: python -m src")
        print("3. Try the example: python examples/example_usage.py")
        sys.exit(0)
    else:
        print("⚠ Some checks failed. Please resolve issues above.")
        print()
        print("For help, see:")
        print("- README.md for installation instructions")
        print("- QUICKSTART.md for getting started")
        sys.exit(1)


if __name__ == "__main__":
    main()
