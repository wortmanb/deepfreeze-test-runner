# Deepfreeze Test Runner

Intelligent test runner for the deepfreeze project that watches for file changes and automatically runs relevant tests.

## Features

- **File Watching**: Monitors deepfreeze source files and automatically triggers tests
- **Smart Test Selection**: Runs only relevant tests based on changed files
- **Full Test Suite**: Option to run complete test suite with coverage
- **Linting Integration**: Automatic code linting with ruff
- **Rich Output**: Color-coded results with progress indicators
- **Configurable**: Multiple run modes and customizable watch patterns
- **Zero Dependencies**: Uses only Python stdlib (except for file watching)

## Installation

```bash
cd ~/git/deepfreeze-test-runner
pip install -e .
```

Or use the standalone script:
```bash
cd ~/git/deepfreeze-test-runner
./deepfreeze-test-runner.py --help
```

## Usage

### Watch Mode (Default)
```bash
deepfreeze-test-runner watch
# Monitors deepfreeze files and runs tests on changes
```

### Run All Tests
```bash
deepfreeze-test-runner test --all
# Runs complete test suite with coverage
```

### Run Specific Tests
```bash
deepfreeze-test-runner test --module cli.test_config
# Runs specific test module
```

### Lint Only
```bash
deepfreeze-test-runner lint
# Runs ruff linting on all source files
```

### Quick Check
```bash
deepfreeze-test-runner check
# Runs linting + basic tests (no coverage)
```

## Configuration

Default configuration looks for deepfreeze at `~/git/deepfreeze`. Override with:
```bash
export DEEPFREEZE_PATH=/path/to/deepfreeze
```

## Smart Test Selection

The runner intelligently selects tests based on file changes:

- **Core changes** (`packages/deepfreeze-core/`) → Runs core tests + integration tests
- **CLI changes** (`packages/deepfreeze-cli/`) → Runs CLI tests + integration tests  
- **Test changes** (`tests/`) → Runs the changed test file
- **Config/setup changes** → Runs full test suite
- **Multiple files** → Combines relevant test selections

## Example Output

```
🔍 Watching deepfreeze project at ~/git/deepfreeze...
📁 Monitoring: *.py files in packages/ and tests/

14:32:15 📝 Changed: packages/deepfreeze-cli/deepfreeze/actions.py
🧪 Running tests for CLI module...
✓ Linting passed (0.2s)
✓ Tests passed: 12/12 (2.1s)
📊 Coverage: 94% (lines: 847/902)

Ready for next change...
```

## Requirements

- Python 3.8+
- deepfreeze project at `~/git/deepfreeze` (or custom path)
- pytest, ruff, and coverage installed in deepfreeze environment

## Integration

The test runner integrates with the existing deepfreeze development workflow:
- Uses the same test commands as CI (`pytest tests/ -v --cov=...`)
- Respects existing package structure and dependencies
- Works with hatch-based development setup
- Compatible with existing GitHub Actions workflow