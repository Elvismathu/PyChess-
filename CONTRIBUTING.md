# Contributing to PyChess 🤝

Thank you for your interest in contributing to PyChess! We welcome contributions from everyone, whether you're fixing a bug, adding a feature, improving documentation, or suggesting enhancements.

---

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Pull Request Process](#pull-request-process)
- [Coding Guidelines](#coding-guidelines)
- [Testing Guidelines](#testing-guidelines)
- [Documentation](#documentation)

---

## 📜 Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive experience for everyone. We expect all contributors to:

- Be respectful and considerate
- Accept constructive criticism gracefully
- Focus on what's best for the community
- Show empathy towards other community members

### Unacceptable Behavior

- Harassment or discriminatory comments
- Trolling or insulting remarks
- Publishing others' private information
- Other conduct which could reasonably be considered inappropriate

---

## 🚀 Getting Started

### First Time Contributors

Never contributed to open source before? Here are some helpful resources:
- [How to Contribute to Open Source](https://opensource.guide/how-to-contribute/)
- [First Timers Only](https://www.firsttimersonly.com/)
- [GitHub Flow Guide](https://guides.github.com/introduction/flow/)

### Finding Issues to Work On

Look for issues labeled:
- `good first issue` - Perfect for newcomers
- `help wanted` - We need community help
- `bug` - Something's broken
- `enhancement` - New feature or improvement
- `documentation` - Improvements to docs

---

## 💡 How Can I Contribute?

### Reporting Bugs 🐛

**Before submitting a bug report:**
- Check the [existing issues](https://github.com/yourusername/pychess/issues) to avoid duplicates
- Try the latest version to see if the issue is already fixed
- Collect relevant information (OS, Python version, error messages)

**How to submit a good bug report:**

Use the bug report template and include:
1. **Clear title** - Descriptive and specific
2. **Steps to reproduce** - Exact steps to trigger the bug
3. **Expected behavior** - What should happen
4. **Actual behavior** - What actually happens
5. **Screenshots** - If applicable
6. **Environment details** - OS, Python version, Pygame version
7. **Error messages** - Full stack trace if available

Example:
```markdown
**Bug:** AI crashes on first move when playing as white

**Steps to reproduce:**
1. Start PyChess
2. Press G twice to select "AI plays WHITE"
3. Game crashes with AttributeError

**Expected:** AI should make first move
**Actual:** Game crashes

**Environment:**
- OS: Windows 11
- Python: 3.10.5
- Pygame: 2.1.2

**Error:**
AttributeError: 'NoneType' object has no attribute 'initial'
```

### Suggesting Enhancements 💡

**Before suggesting an enhancement:**
- Check if it's already suggested or implemented
- Consider if it aligns with project goals
- Think about how it benefits all users

**How to suggest an enhancement:**

1. Use the feature request template
2. Provide clear use case
3. Explain expected behavior
4. Include mockups/examples if applicable
5. Consider implementation complexity

Example:
```markdown
**Feature:** Add move history display

**Use case:** Players want to review their game moves

**Description:**
Display a scrollable list of moves in algebraic notation on the right side of the board.

**Benefits:**
- Learn from past moves
- Analyze games
- Share game notation

**Mockup:** [attach image]
```

### Contributing Code 💻

We accept pull requests for:
- Bug fixes
- New features
- Performance improvements
- Code refactoring
- Test additions

See [Pull Request Process](#pull-request-process) below.

### Improving Documentation 📝

Documentation improvements are always welcome:
- Fix typos or unclear explanations
- Add examples
- Improve code comments
- Create tutorials
- Translate documentation

### Designing Themes 🎨

Want to add a new visual theme?

1. Choose a color palette (light, dark, trace colors)
2. Test color combinations for readability
3. Add theme to `src/config.py`
4. Test with glowing border effect
5. Update theme documentation

### Enhancing AI 🤖

AI improvements welcome:
- Better position evaluation
- Opening book expansion
- Search optimizations
- New difficulty levels
- Endgame knowledge

---

## 🛠️ Development Setup

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Git
- Code editor (VS Code, PyCharm, etc.)

### Setup Steps

1. **Fork the repository**
   ```bash
   # Click "Fork" on GitHub
   ```

2. **Clone your fork**
   ```bash
   git clone https://github.com/YOUR-USERNAME/pychess.git
   cd pychess
   ```

3. **Add upstream remote**
   ```bash
   git remote add upstream https://github.com/ORIGINAL-OWNER/pychess.git
   ```

4. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # Activate (Windows)
   venv\Scripts\activate
   
   # Activate (macOS/Linux)
   source venv/bin/activate
   ```

5. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # For testing
   ```

6. **Run the game**
   ```bash
   python src/main.py
   ```

### Development Workflow

1. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/bug-description
   ```

2. **Make your changes**
   - Write code
   - Add tests
   - Update documentation

3. **Test your changes**
   ```bash
   python -m pytest tests/
   python src/main.py  # Manual testing
   ```

4. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add feature: description of changes"
   ```

5. **Keep your fork updated**
   ```bash
   git fetch upstream
   git merge upstream/main
   ```

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

---

## 🔄 Pull Request Process

### Before Submitting

- [ ] Code follows project style guidelines
- [ ] All tests pass
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] Commit messages are clear
- [ ] No merge conflicts

### Submitting PR

1. **Go to GitHub** and open a Pull Request
2. **Fill out the PR template** completely
3. **Link related issues** (e.g., "Fixes #123")
4. **Request review** from maintainers
5. **Be responsive** to feedback

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Performance improvement
- [ ] Documentation update

## Testing
How was this tested?

## Checklist
- [ ] Code follows style guidelines
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] All tests pass

## Screenshots (if applicable)
[Add screenshots]
```

### Review Process

1. Maintainer reviews your PR
2. Feedback provided (if needed)
3. You address feedback
4. Maintainer approves
5. PR merged! 🎉

**Timeline:** We aim to review PRs within 3-5 days.

---

## 📐 Coding Guidelines

### Python Style

Follow [PEP 8](https://pep8.org/) with these specifics:

**Naming Conventions:**
```python
# Classes: PascalCase
class ChessBoard:
    pass

# Functions/methods: snake_case
def calculate_moves():
    pass

# Constants: UPPER_SNAKE_CASE
MAX_DEPTH = 5

# Private methods: _leading_underscore
def _internal_helper():
    pass
```

**Code Structure:**
```python
# Imports at top
import sys
import pygame
from const import *

# Class definitions
class Game:
    def __init__(self):
        # Initialize
        pass
    
    def public_method(self):
        # Public interface
        pass
    
    def _private_method(self):
        # Internal logic
        pass
```

**Comments:**
```python
# Good: Explain WHY, not WHAT
# Cache position to avoid recalculation
self.cache[key] = value

# Bad: Obvious comment
# Set cache value
self.cache[key] = value
```

**Docstrings:**
```python
def calculate_moves(self, piece, row, col):
    """
    Calculate all legal moves for a piece.
    
    Args:
        piece (Piece): The chess piece
        row (int): Starting row (0-7)
        col (int): Starting column (0-7)
    
    Returns:
        list: List of Move objects
    """
    pass
```

### Code Organization

- Keep functions small (<50 lines)
- One class per file (generally)
- Group related functions
- Avoid deep nesting (max 3-4 levels)

### Performance

- Profile before optimizing
- Document performance-critical sections
- Avoid premature optimization
- Use appropriate data structures

---

## 🧪 Testing Guidelines

### Running Tests

```bash
# All tests
python -m pytest tests/

# Specific test
python -m pytest tests/test_board.py

# With coverage
python -m pytest --cov=src tests/
```

### Writing Tests

```python
import pytest
from src.board import Board

class TestBoard:
    def test_board_initialization(self):
        """Test that board initializes correctly"""
        board = Board()
        assert len(board.squares) == 8
        assert len(board.squares[0]) == 8
    
    def test_piece_movement(self):
        """Test that pieces move correctly"""
        board = Board()
        # Test logic here
        assert board.valid_move(piece, move)
```

### Test Coverage

Aim for:
- 80%+ overall coverage
- 100% for critical paths (move validation, AI)
- All bug fixes have tests

---

## 📚 Documentation

### Code Documentation

- Add docstrings to all public functions/classes
- Comment complex logic
- Update README for user-facing changes

### Updating Docs

When adding features:
1. Update README.md
2. Update relevant .md files in docs/
3. Add examples if applicable
4. Update CHANGELOG.md

### Documentation Style

- Clear and concise
- Use examples
- Consider all skill levels
- Keep up to date

---

## 🏅 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in documentation

---

## ❓ Questions?

- Open a [Discussion](https://github.com/yourusername/pychess/discussions)
- Ask in issues with `question` label
- Check existing documentation

---

## 🎉 Thank You!

Every contribution matters, whether it's:
- A single typo fix
- A massive new feature
- Helping other users
- Spreading the word

**Happy Contributing!** 🎮♟️

---

<div align="center">

Made with ❤️ by the PyChess Community

[⬆ Back to Top](#contributing-to-pychess-)

</div>
