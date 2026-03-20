# GitHub Setup Guide 🚀

Complete step-by-step guide to publish PyChess on GitHub.

---

## 📋 Prerequisites

Before you begin, make sure you have:

- [ ] GitHub account created (free at https://github.com)
- [ ] Git installed on your computer
  - Windows: Download from https://git-scm.com
  - Mac: `brew install git` or comes with Xcode
  - Linux: `sudo apt install git` or `sudo yum install git`
- [ ] PyChess game files ready

---

## 🎯 Quick Start (5 Minutes)

### Step 1: Create Repository on GitHub

1. Go to https://github.com
2. Click the **"+"** icon (top right) → **"New repository"**
3. Fill in details:
   - **Repository name:** `pychess` (or `PyChess`)
   - **Description:** "Professional chess game with AI - 13 themes, 4 difficulty levels"
   - **Visibility:** Choose Public or Private
   - **✅ Add README:** **UNCHECK** (we have our own)
   - **Add .gitignore:** **UNCHECK** (we have our own)
   - **Choose license:** **UNCHECK** (we have MIT license)
4. Click **"Create repository"**

### Step 2: Prepare Your Local Files

1. Open terminal/command prompt
2. Navigate to your PyChess folder:
   ```bash
   cd path/to/PyChess_No_Crash
   ```

3. Copy all GitHub files into your PyChess directory:
   ```bash
   # Copy README.md
   # Copy LICENSE
   # Copy .gitignore
   # Copy CONTRIBUTING.md
   # Copy CHANGELOG.md
   # Copy requirements.txt
   # Copy .github/ folder
   ```

### Step 3: Initialize Git Repository

```bash
# Initialize git in your folder
git init

# Add all files
git add .

# Create first commit
git commit -m "Initial commit: PyChess v2.0.0 - Production Ready"
```

### Step 4: Connect to GitHub

Replace `YOUR-USERNAME` and `YOUR-REPO-NAME` with your actual GitHub username and repository name:

```bash
# Add GitHub as remote
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO-NAME.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

### Step 5: Verify Upload

1. Go to your GitHub repository page
2. Refresh the page
3. You should see all your files! ✅

---

## 📁 Recommended Folder Structure

Make sure your repository looks like this:

```
pychess/
├── .github/
│   └── workflows/
│       └── ci.yml
├── assets/
│   ├── images/
│   │   ├── imgs-80px/
│   │   └── imgs-128px/
│   └── sounds/
├── docs/
│   ├── PROFESSIONAL_PROPOSAL.md
│   ├── EXECUTIVE_SUMMARY.md
│   ├── SYSTEM_REQUIREMENTS.md
│   ├── THEMES_GUIDE.md
│   └── ... (other documentation)
├── src/
│   ├── main.py
│   ├── game.py
│   ├── board.py
│   ├── ai.py
│   └── ... (all source files)
├── .gitignore
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
└── requirements.txt
```

---

## 🔧 Detailed Setup Instructions

### Option 1: Using Git Command Line (Recommended)

#### 1. Install Git

**Windows:**
```bash
# Download and install from https://git-scm.com
# Or use chocolatey:
choco install git
```

**Mac:**
```bash
brew install git
```

**Linux:**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install git

# Fedora/RHEL
sudo yum install git
```

#### 2. Configure Git (First Time Only)

```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

#### 3. Initialize Repository

```bash
# Navigate to PyChess folder
cd /path/to/your/PyChess

# Initialize git
git init

# Add all files
git add .

# Check what will be committed
git status

# Make first commit
git commit -m "feat: Initial release v2.0.0 - Full chess game with AI"
```

#### 4. Create GitHub Repository

1. Go to GitHub.com
2. Click "+" → "New repository"
3. Fill in details (see Quick Start)
4. **DO NOT** initialize with README

#### 5. Push to GitHub

```bash
# Add remote (replace with your URL)
git remote add origin https://github.com/YOUR-USERNAME/pychess.git

# Verify remote
git remote -v

# Push
git branch -M main
git push -u origin main
```

#### 6. Enter Credentials

- **HTTPS:** Enter GitHub username and password/token
- **SSH:** Set up SSH keys (more secure, no password needed)

### Option 2: Using GitHub Desktop (Easier)

#### 1. Install GitHub Desktop

Download from: https://desktop.github.com

#### 2. Sign In

- Open GitHub Desktop
- Sign in with your GitHub account

#### 3. Add Repository

- File → Add Local Repository
- Choose your PyChess folder
- Click "Create Repository"

#### 4. Make Initial Commit

- You'll see all changed files
- Add commit message: "Initial commit: PyChess v2.0.0"
- Click "Commit to main"

#### 5. Publish to GitHub

- Click "Publish repository"
- Choose name, description
- Select public/private
- Click "Publish repository"

Done! ✅

---

## 📝 After Publishing

### 1. Add Topics/Tags

On your GitHub repository page:
1. Click ⚙️ (Settings icon) next to "About"
2. Add topics:
   - `python`
   - `pygame`
   - `chess`
   - `game`
   - `ai`
   - `minimax`
   - `chess-engine`
   - `education`
3. Save changes

### 2. Add Description

In the "About" section:
```
Professional chess game with intelligent AI, 13 stunning themes, and 4 difficulty levels. Runs on Python/Pygame - completely offline, privacy-first.
```

### 3. Add Website (Optional)

If you create a website/documentation page, add the URL in "About"

### 4. Enable Issues

Settings → Features → ✅ Issues

### 5. Enable Discussions (Optional)

Settings → Features → ✅ Discussions

### 6. Create First Release

1. Go to "Releases" (right sidebar)
2. Click "Create a new release"
3. Fill in:
   - **Tag:** `v2.0.0`
   - **Title:** `PyChess v2.0.0 - Production Ready`
   - **Description:** Copy from CHANGELOG.md
   - **Attach files:** Upload PyChess_CRASH_FREE.zip
4. Click "Publish release"

---

## 🎨 Customize Your Repository

### Add Repository Banner/Logo

1. Create `assets/banner.png` (recommended size: 1280x640)
2. Update README.md:
   ```markdown
   ![PyChess Banner](assets/banner.png)
   ```

### Add Screenshots

1. Create `screenshots/` folder
2. Take screenshots of:
   - Gameplay
   - Different themes
   - Help overlay
   - AI playing
3. Upload to `screenshots/`
4. Update README.md with image links

### Update Badges

In README.md, replace placeholder badges with real ones:

```markdown
![GitHub Stars](https://img.shields.io/github/stars/YOUR-USERNAME/pychess?style=social)
![GitHub Forks](https://img.shields.io/github/forks/YOUR-USERNAME/pychess?style=social)
![GitHub Issues](https://img.shields.io/github/issues/YOUR-USERNAME/pychess)
![License](https://img.shields.io/github/license/YOUR-USERNAME/pychess)
```

---

## 🔄 Regular Updates Workflow

### Making Changes

```bash
# 1. Make changes to code
# 2. Test changes

# 3. Add changed files
git add .

# 4. Commit with clear message
git commit -m "fix: Resolve AI crash on first move"

# 5. Push to GitHub
git push
```

### Commit Message Format

Use conventional commits:

```bash
feat: Add new theme (new feature)
fix: Fix AI crash (bug fix)
docs: Update README (documentation)
style: Format code (formatting)
refactor: Reorganize board.py (refactoring)
perf: Optimize move validation (performance)
test: Add unit tests (testing)
```

### Creating Branches

For new features:

```bash
# Create and switch to new branch
git checkout -b feature/undo-redo

# Make changes, commit
git add .
git commit -m "feat: Add undo/redo functionality"

# Push branch
git push -u origin feature/undo-redo

# On GitHub: Create Pull Request
```

---

## 🐛 Troubleshooting

### Error: "failed to push some refs"

**Solution:**
```bash
# Pull changes first
git pull origin main --rebase

# Then push
git push origin main
```

### Error: "Permission denied (publickey)"

**Solution:** Use HTTPS instead:
```bash
git remote set-url origin https://github.com/YOUR-USERNAME/pychess.git
```

Or set up SSH keys: https://docs.github.com/en/authentication/connecting-to-github-with-ssh

### Error: "large files"

**Solution:** Check .gitignore includes:
```
*.zip
*.7z
__pycache__/
```

### Files Not Showing on GitHub

**Check:**
1. Are they in .gitignore? (they won't upload)
2. Did you `git add` them?
3. Did you `git commit`?
4. Did you `git push`?

---

## 📚 Useful Git Commands

```bash
# Check status
git status

# See commit history
git log --oneline

# See changes
git diff

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo changes to file
git checkout -- filename.py

# Remove file from git (keep local)
git rm --cached filename.py

# Update .gitignore and apply
git rm -r --cached .
git add .
git commit -m "Update .gitignore"
```

---

## 🎯 Next Steps After GitHub Upload

1. **Share your repository:**
   - Twitter/X: "Just released PyChess! 🎮♟️"
   - Reddit: r/python, r/pygame, r/chess
   - Hacker News
   - Dev.to

2. **Add to Python package index (PyPI):**
   ```bash
   pip install twine
   python setup.py sdist bdist_wheel
   twine upload dist/*
   ```

3. **Create documentation website:**
   - Use GitHub Pages
   - Or https://readthedocs.org

4. **Get feedback:**
   - Ask friends to try
   - Share with chess communities
   - Request code reviews

---

## ✅ Checklist Before Publishing

- [ ] All files copied to PyChess folder
- [ ] README.md updated with your info
- [ ] LICENSE has correct year and name
- [ ] .gitignore in place
- [ ] Git initialized (`git init`)
- [ ] All files added (`git add .`)
- [ ] Initial commit made
- [ ] GitHub repository created
- [ ] Remote added and pushed
- [ ] Repository is public (if you want)
- [ ] Topics/tags added
- [ ] Description added
- [ ] First release created

---

## 🎉 Success!

Your PyChess is now on GitHub! 🎊

**Repository URL:** `https://github.com/YOUR-USERNAME/pychess`

**Share it:**
```
Check out PyChess! 🎮♟️
A professional chess game with AI built in Python
https://github.com/YOUR-USERNAME/pychess
```

---

## 📞 Need Help?

- **Git Documentation:** https://git-scm.com/doc
- **GitHub Guides:** https://guides.github.com
- **GitHub Community:** https://github.community

---

**Good luck with your GitHub repository!** 🚀
