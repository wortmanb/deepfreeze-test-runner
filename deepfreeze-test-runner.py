#!/usr/bin/env python3
"""
Deepfreeze Test Runner

Intelligent test runner that watches for file changes in the deepfreeze project
and automatically runs relevant tests.
"""

import os
import sys
import time
import subprocess
import argparse
import threading
import signal
from pathlib import Path
from typing import Set, List, Optional, Dict
from datetime import datetime
import re
import json


class Colors:
    """ANSI color codes for terminal output"""
    RESET = '\033[0m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    DIM = '\033[2m'


class DeepfreezeTestRunner:
    """Main test runner class"""
    
    def __init__(self, deepfreeze_path: str = None):
        self.deepfreeze_path = Path(deepfreeze_path or os.path.expanduser("~/git/deepfreeze"))
        self.running = True
        self.last_check = {}
        
        # Validate deepfreeze project exists
        if not self.deepfreeze_path.exists():
            self.error(f"Deepfreeze project not found at {self.deepfreeze_path}")
            sys.exit(1)
            
        if not (self.deepfreeze_path / "packages").exists():
            self.error(f"Invalid deepfreeze project structure at {self.deepfreeze_path}")
            sys.exit(1)
    
    def log(self, message: str, color: str = Colors.WHITE):
        """Log a message with timestamp and color"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"{Colors.DIM}{timestamp}{Colors.RESET} {color}{message}{Colors.RESET}")
    
    def success(self, message: str):
        self.log(f"✓ {message}", Colors.GREEN)
    
    def error(self, message: str):
        self.log(f"✗ {message}", Colors.RED)
    
    def warning(self, message: str):
        self.log(f"⚠ {message}", Colors.YELLOW)
    
    def info(self, message: str):
        self.log(f"ℹ {message}", Colors.CYAN)
    
    def debug(self, message: str):
        self.log(f"🐛 {message}", Colors.DIM)
    
    def run_command(self, cmd: List[str], cwd: Path = None, capture_output: bool = True) -> subprocess.CompletedProcess:
        """Run a command and return the result"""
        cwd = cwd or self.deepfreeze_path
        try:
            result = subprocess.run(
                cmd, 
                cwd=cwd, 
                capture_output=capture_output,
                text=True,
                timeout=300  # 5 minute timeout
            )
            return result
        except subprocess.TimeoutExpired:
            self.error(f"Command timed out: {' '.join(cmd)}")
            return subprocess.CompletedProcess(cmd, 1, "", "Command timed out")
        except Exception as e:
            self.error(f"Command failed: {' '.join(cmd)}: {e}")
            return subprocess.CompletedProcess(cmd, 1, "", str(e))
    
    def get_changed_files(self) -> Set[Path]:
        """Get files that have changed since last check"""
        changed = set()
        
        # Check all Python files in packages/ and tests/
        for pattern in ["packages/**/*.py", "tests/**/*.py"]:
            for file_path in self.deepfreeze_path.glob(pattern):
                if file_path.is_file():
                    try:
                        mtime = file_path.stat().st_mtime
                        if file_path not in self.last_check or mtime > self.last_check[file_path]:
                            changed.add(file_path)
                            self.last_check[file_path] = mtime
                    except OSError:
                        continue  # File might have been deleted
        
        return changed
    
    def categorize_changes(self, changed_files: Set[Path]) -> Dict[str, List[Path]]:
        """Categorize changed files to determine which tests to run"""
        categories = {
            'core': [],
            'cli': [],
            'tests': [],
            'config': [],
            'other': []
        }
        
        for file_path in changed_files:
            rel_path = file_path.relative_to(self.deepfreeze_path)
            
            if 'deepfreeze-core' in str(rel_path):
                categories['core'].append(file_path)
            elif 'deepfreeze-cli' in str(rel_path):
                categories['cli'].append(file_path)
            elif str(rel_path).startswith('tests/'):
                categories['tests'].append(file_path)
            elif rel_path.name in ['setup.py', 'pyproject.toml', 'requirements.txt'] or '.yml' in rel_path.name:
                categories['config'].append(file_path)
            else:
                categories['other'].append(file_path)
        
        return categories
    
    def determine_test_strategy(self, categories: Dict[str, List[Path]]) -> Dict[str, any]:
        """Determine what tests to run based on changed files"""
        strategy = {
            'run_linting': True,
            'test_modules': set(),
            'run_coverage': False,
            'reason': []
        }
        
        # If config files changed, run everything
        if categories['config']:
            strategy['test_modules'].add('tests/')
            strategy['run_coverage'] = True
            strategy['reason'].append("Config files changed")
            return strategy
        
        # If core files changed, run core tests
        if categories['core']:
            strategy['test_modules'].add('tests/core/')
            strategy['reason'].append(f"Core files changed ({len(categories['core'])} files)")
        
        # If CLI files changed, run CLI tests
        if categories['cli']:
            strategy['test_modules'].add('tests/cli/')
            strategy['reason'].append(f"CLI files changed ({len(categories['cli'])} files)")
        
        # If specific test files changed, run those
        if categories['tests']:
            for test_file in categories['tests']:
                rel_path = test_file.relative_to(self.deepfreeze_path)
                strategy['test_modules'].add(str(rel_path))
            strategy['reason'].append(f"Test files changed ({len(categories['tests'])} files)")
        
        # If nothing specific, run basic tests
        if not strategy['test_modules']:
            strategy['test_modules'].add('tests/cli/test_package.py')  # Quick smoke test
            strategy['reason'].append("Other files changed")
        
        # Enable coverage for multiple modules
        if len(strategy['test_modules']) > 1:
            strategy['run_coverage'] = True
        
        return strategy
    
    def run_linting(self) -> bool:
        """Run ruff linting on the project"""
        self.info("Running linting...")
        start_time = time.time()
        
        success = True
        for package in ['deepfreeze-core', 'deepfreeze-cli']:
            package_path = self.deepfreeze_path / 'packages' / package
            if not package_path.exists():
                continue
                
            source_dir = 'deepfreeze_core' if 'core' in package else 'deepfreeze'
            result = self.run_command(['ruff', 'check', source_dir], cwd=package_path)
            
            if result.returncode != 0:
                success = False
                self.error(f"Linting failed for {package}")
                if result.stdout:
                    print(result.stdout)
                if result.stderr:
                    print(result.stderr)
        
        duration = time.time() - start_time
        if success:
            self.success(f"Linting passed ({duration:.1f}s)")
        else:
            self.error(f"Linting failed ({duration:.1f}s)")
        
        return success
    
    def run_tests(self, test_modules: Set[str], run_coverage: bool = False) -> bool:
        """Run pytest on specified modules"""
        if not test_modules:
            return True
        
        self.info(f"Running tests for: {', '.join(test_modules)}")
        start_time = time.time()
        
        # Build pytest command
        cmd = ['pytest']
        
        # Add test modules
        for module in test_modules:
            cmd.append(module)
        
        # Add coverage if requested
        if run_coverage:
            cmd.extend(['--cov=deepfreeze_core', '--cov=deepfreeze', '--cov-report=term-missing'])
        
        # Add verbosity
        cmd.append('-v')
        
        # Run tests
        result = self.run_command(cmd, capture_output=False)
        duration = time.time() - start_time
        
        if result.returncode == 0:
            self.success(f"Tests passed ({duration:.1f}s)")
            return True
        else:
            self.error(f"Tests failed ({duration:.1f}s)")
            return False
    
    def run_full_test_suite(self) -> bool:
        """Run the complete test suite with coverage"""
        self.info("Running full test suite...")
        start_time = time.time()
        
        # First run linting
        if not self.run_linting():
            return False
        
        # Then run all tests with coverage
        cmd = ['pytest', 'tests/', '-v', '--cov=deepfreeze_core', '--cov=deepfreeze', '--cov-report=xml']
        result = self.run_command(cmd, capture_output=False)
        
        duration = time.time() - start_time
        if result.returncode == 0:
            self.success(f"Full test suite passed ({duration:.1f}s)")
            return True
        else:
            self.error(f"Full test suite failed ({duration:.1f}s)")
            return False
    
    def handle_changes(self, changed_files: Set[Path]):
        """Handle detected file changes"""
        if not changed_files:
            return
        
        # Show what changed
        self.log(f"📝 Changed: {len(changed_files)} file(s)", Colors.YELLOW)
        for file_path in sorted(changed_files):
            rel_path = file_path.relative_to(self.deepfreeze_path)
            self.debug(f"  {rel_path}")
        
        # Categorize changes and determine test strategy
        categories = self.categorize_changes(changed_files)
        strategy = self.determine_test_strategy(categories)
        
        # Show test plan
        self.info(f"Test strategy: {', '.join(strategy['reason'])}")
        
        # Run linting if requested
        if strategy['run_linting']:
            if not self.run_linting():
                return  # Don't run tests if linting fails
        
        # Run tests
        self.run_tests(strategy['test_modules'], strategy['run_coverage'])
        
        print()  # Add some space
        self.log("Ready for next change...", Colors.DIM)
    
    def watch_files(self):
        """Watch for file changes and trigger tests"""
        self.log(f"🔍 Watching deepfreeze project at {self.deepfreeze_path}...", Colors.CYAN)
        self.log("📁 Monitoring: *.py files in packages/ and tests/", Colors.DIM)
        print()
        
        # Initial scan to populate last_check
        self.get_changed_files()
        self.log("Ready for changes...", Colors.DIM)
        
        try:
            while self.running:
                changed_files = self.get_changed_files()
                if changed_files:
                    self.handle_changes(changed_files)
                time.sleep(1)  # Check every second
        except KeyboardInterrupt:
            self.log("👋 Stopping file watcher...", Colors.YELLOW)
    
    def stop(self):
        """Stop the test runner"""
        self.running = False


def signal_handler(signum, frame, runner):
    """Handle Ctrl+C gracefully"""
    runner.stop()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Deepfreeze Test Runner")
    parser.add_argument('--deepfreeze-path', help='Path to deepfreeze project')
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Watch command (default)
    watch_parser = subparsers.add_parser('watch', help='Watch files and run tests on changes')
    
    # Test command
    test_parser = subparsers.add_parser('test', help='Run tests')
    test_parser.add_argument('--all', action='store_true', help='Run all tests with coverage')
    test_parser.add_argument('--module', help='Run specific test module')
    
    # Lint command
    lint_parser = subparsers.add_parser('lint', help='Run linting only')
    
    # Check command
    check_parser = subparsers.add_parser('check', help='Run linting and basic tests')
    
    args = parser.parse_args()
    
    # Default to watch if no command specified
    if not args.command:
        args.command = 'watch'
    
    # Create runner
    runner = DeepfreezeTestRunner(args.deepfreeze_path)
    
    # Set up signal handler for graceful shutdown
    signal.signal(signal.SIGINT, lambda s, f: signal_handler(s, f, runner))
    signal.signal(signal.SIGTERM, lambda s, f: signal_handler(s, f, runner))
    
    try:
        if args.command == 'watch':
            runner.watch_files()
        elif args.command == 'test':
            if args.all:
                success = runner.run_full_test_suite()
                sys.exit(0 if success else 1)
            elif args.module:
                success = runner.run_tests({args.module})
                sys.exit(0 if success else 1)
            else:
                runner.error("Use --all or --module with test command")
                sys.exit(1)
        elif args.command == 'lint':
            success = runner.run_linting()
            sys.exit(0 if success else 1)
        elif args.command == 'check':
            success = runner.run_linting()
            if success:
                success = runner.run_tests({'tests/cli/test_package.py'})
            sys.exit(0 if success else 1)
        
    except Exception as e:
        runner.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()