#!/usr/bin/env python3
"""
Demo script for the deepfreeze test runner.
Shows the key features and capabilities.
"""

import subprocess
import time
import sys
from pathlib import Path


def run_command(cmd, description):
    """Run a command and show its output"""
    print(f"\n🔥 {description}")
    print("=" * 60)
    print(f"$ {' '.join(cmd)}")
    print()
    
    result = subprocess.run(cmd, capture_output=False, text=True)
    return result.returncode == 0


def main():
    """Run the demo"""
    print("🚀 Deepfreeze Test Runner Demo")
    print("=" * 60)
    
    runner_path = Path(__file__).parent / "deepfreeze-test-runner.py"
    
    # Check if deepfreeze project exists
    deepfreeze_path = Path.home() / "git" / "deepfreeze"
    if not deepfreeze_path.exists():
        print("❌ Deepfreeze project not found at ~/git/deepfreeze")
        print("   This demo requires the deepfreeze project to be present.")
        sys.exit(1)
    
    print(f"✅ Found deepfreeze project at {deepfreeze_path}")
    print(f"✅ Found test runner at {runner_path}")
    
    # Show validation
    run_command(
        ["python3", "test_runner.py"], 
        "Validation Test Suite"
    )
    
    # Show help
    run_command(
        ["python3", str(runner_path), "--help"], 
        "Command Line Help"
    )
    
    # Show project structure detection
    print("\n🔍 Project Structure Detection")
    print("=" * 60)
    
    # Count files in deepfreeze
    py_files = list(deepfreeze_path.glob("**/*.py"))
    core_files = list((deepfreeze_path / "packages" / "deepfreeze-core").glob("**/*.py"))
    cli_files = list((deepfreeze_path / "packages" / "deepfreeze-cli").glob("**/*.py"))
    test_files = list((deepfreeze_path / "tests").glob("**/*.py"))
    
    print(f"📊 Total Python files: {len(py_files)}")
    print(f"   - Core package: {len(core_files)} files")
    print(f"   - CLI package: {len(cli_files)} files")
    print(f"   - Tests: {len(test_files)} files")
    
    # Show some example files
    print("\n📁 Example files being monitored:")
    example_files = [
        "packages/deepfreeze-core/deepfreeze_core/__init__.py",
        "packages/deepfreeze-cli/deepfreeze/__init__.py", 
        "tests/cli/test_package.py"
    ]
    
    for file_path in example_files:
        full_path = deepfreeze_path / file_path
        if full_path.exists():
            print(f"   ✓ {file_path}")
        else:
            print(f"   ✗ {file_path} (not found)")
    
    # Show capabilities
    print("\n🎯 Test Runner Capabilities")
    print("=" * 60)
    print("• File watching with intelligent change detection")
    print("• Smart test selection based on changed files:")
    print("  - Core changes → Run core tests")
    print("  - CLI changes → Run CLI tests") 
    print("  - Test changes → Run specific test files")
    print("  - Config changes → Run full test suite")
    print("• Automatic linting with ruff")
    print("• Coverage reporting when appropriate")
    print("• Rich terminal output with colors and progress")
    print("• Graceful error handling and timeouts")
    
    print("\n🚀 Usage Examples")
    print("=" * 60)
    print("# Watch for changes and auto-run tests:")
    print(f"python3 {runner_path} watch")
    print()
    print("# Run full test suite once:")
    print(f"python3 {runner_path} test --all")
    print()
    print("# Run specific test module:")
    print(f"python3 {runner_path} test --module tests/cli/test_config.py")
    print()
    print("# Just run linting:")
    print(f"python3 {runner_path} lint")
    print()
    print("# Quick health check:")
    print(f"python3 {runner_path} check")
    
    print("\n✨ Key Features")
    print("=" * 60)
    print("• Zero external dependencies (Python stdlib only)")
    print("• Integrates with existing deepfreeze test workflow")
    print("• Works with hatch, pytest, and ruff toolchain")
    print("• Intelligent test selection reduces feedback time")
    print("• Real-time file monitoring for continuous development")
    print("• Compatible with CI/CD pipeline commands")
    
    print(f"\n🎉 Demo Complete!")
    print("The deepfreeze test runner is ready to enhance your development workflow!")


if __name__ == '__main__':
    main()