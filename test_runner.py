#!/usr/bin/env python3
"""
Test script for the deepfreeze test runner.
Validates that it can detect the deepfreeze project and basic functionality works.
"""

import sys
import os
from pathlib import Path

# Add the current directory to path so we can import the runner
sys.path.insert(0, str(Path(__file__).parent))

from deepfreeze_test_runner import DeepfreezeTestRunner, Colors


def test_runner_initialization():
    """Test that the runner can initialize with the deepfreeze project"""
    print(f"{Colors.CYAN}Testing runner initialization...{Colors.RESET}")
    
    # Test with default path
    try:
        runner = DeepfreezeTestRunner()
        print(f"{Colors.GREEN}✓ Default path initialization: {runner.deepfreeze_path}{Colors.RESET}")
        return runner
    except SystemExit:
        print(f"{Colors.RED}✗ Default path not found{Colors.RESET}")
        return None


def test_command_execution(runner):
    """Test basic command execution"""
    if not runner:
        return False
    
    print(f"{Colors.CYAN}Testing command execution...{Colors.RESET}")
    
    # Test a simple command
    result = runner.run_command(['python3', '--version'])
    if result.returncode == 0:
        print(f"{Colors.GREEN}✓ Command execution works{Colors.RESET}")
        return True
    else:
        print(f"{Colors.RED}✗ Command execution failed{Colors.RESET}")
        return False


def test_file_discovery(runner):
    """Test file discovery in the deepfreeze project"""
    if not runner:
        return False
    
    print(f"{Colors.CYAN}Testing file discovery...{Colors.RESET}")
    
    # Check for expected directories
    expected_dirs = ['packages', 'tests']
    all_found = True
    
    for dir_name in expected_dirs:
        dir_path = runner.deepfreeze_path / dir_name
        if dir_path.exists():
            print(f"{Colors.GREEN}✓ Found {dir_name}/ directory{Colors.RESET}")
        else:
            print(f"{Colors.RED}✗ Missing {dir_name}/ directory{Colors.RESET}")
            all_found = False
    
    # Count Python files
    py_files = list(runner.deepfreeze_path.glob("**/*.py"))
    print(f"{Colors.BLUE}ℹ Found {len(py_files)} Python files{Colors.RESET}")
    
    return all_found


def test_change_categorization(runner):
    """Test the change categorization logic"""
    if not runner:
        return False
    
    print(f"{Colors.CYAN}Testing change categorization...{Colors.RESET}")
    
    # Create some mock changed files
    base_path = runner.deepfreeze_path
    mock_changes = {
        base_path / "packages/deepfreeze-core/deepfreeze_core/actions.py",
        base_path / "packages/deepfreeze-cli/deepfreeze/cli.py",
        base_path / "tests/cli/test_config.py",
        base_path / "pyproject.toml",
    }
    
    categories = runner.categorize_changes(mock_changes)
    
    # Check categorization
    tests_passed = 0
    total_tests = 4
    
    if categories['core']:
        print(f"{Colors.GREEN}✓ Core changes detected{Colors.RESET}")
        tests_passed += 1
    else:
        print(f"{Colors.RED}✗ Core changes not detected{Colors.RESET}")
    
    if categories['cli']:
        print(f"{Colors.GREEN}✓ CLI changes detected{Colors.RESET}")
        tests_passed += 1
    else:
        print(f"{Colors.RED}✗ CLI changes not detected{Colors.RESET}")
    
    if categories['tests']:
        print(f"{Colors.GREEN}✓ Test changes detected{Colors.RESET}")
        tests_passed += 1
    else:
        print(f"{Colors.RED}✗ Test changes not detected{Colors.RESET}")
    
    if categories['config']:
        print(f"{Colors.GREEN}✓ Config changes detected{Colors.RESET}")
        tests_passed += 1
    else:
        print(f"{Colors.RED}✗ Config changes not detected{Colors.RESET}")
    
    return tests_passed == total_tests


def test_strategy_determination(runner):
    """Test the test strategy determination"""
    if not runner:
        return False
    
    print(f"{Colors.CYAN}Testing strategy determination...{Colors.RESET}")
    
    # Test different scenarios
    scenarios = [
        {
            'name': 'Config change',
            'categories': {'config': ['pyproject.toml'], 'core': [], 'cli': [], 'tests': [], 'other': []},
            'should_run_all': True
        },
        {
            'name': 'Core change',
            'categories': {'config': [], 'core': ['core/actions.py'], 'cli': [], 'tests': [], 'other': []},
            'should_run_all': False
        },
        {
            'name': 'CLI change',
            'categories': {'config': [], 'core': [], 'cli': ['cli/main.py'], 'tests': [], 'other': []},
            'should_run_all': False
        }
    ]
    
    all_passed = True
    for scenario in scenarios:
        strategy = runner.determine_test_strategy(scenario['categories'])
        
        if scenario['should_run_all']:
            if 'tests/' in strategy['test_modules']:
                print(f"{Colors.GREEN}✓ {scenario['name']}: Full test suite selected{Colors.RESET}")
            else:
                print(f"{Colors.RED}✗ {scenario['name']}: Should run full test suite{Colors.RESET}")
                all_passed = False
        else:
            if len(strategy['test_modules']) > 0 and 'tests/' not in strategy['test_modules']:
                print(f"{Colors.GREEN}✓ {scenario['name']}: Selective tests selected{Colors.RESET}")
            else:
                print(f"{Colors.RED}✗ {scenario['name']}: Should run selective tests{Colors.RESET}")
                all_passed = False
    
    return all_passed


def run_tests():
    """Run all validation tests"""
    print(f"{Colors.BOLD}🧪 Deepfreeze Test Runner Validation{Colors.RESET}")
    print("=" * 50)
    
    runner = test_runner_initialization()
    tests = [
        ("Command Execution", test_command_execution, runner),
        ("File Discovery", test_file_discovery, runner),
        ("Change Categorization", test_change_categorization, runner),
        ("Strategy Determination", test_strategy_determination, runner),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func, arg in tests:
        print(f"\n{Colors.YELLOW}Running {test_name}...{Colors.RESET}")
        if test_func(arg):
            passed += 1
    
    print(f"\n{Colors.BOLD}Results:{Colors.RESET}")
    if passed == total:
        print(f"{Colors.GREEN}✓ All {total} tests passed!{Colors.RESET}")
        return True
    else:
        print(f"{Colors.RED}✗ {total - passed}/{total} tests failed{Colors.RESET}")
        return False


if __name__ == '__main__':
    success = run_tests()
    if not success:
        print(f"\n{Colors.YELLOW}Note: Some tests may fail if deepfreeze is not properly set up{Colors.RESET}")
    sys.exit(0 if success else 1)