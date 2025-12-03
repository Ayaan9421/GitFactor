
# 🤖 GitFactor

Your Automated Code Refactoring Assistant — Powered by AI

✨ Crafted by **Ayaan Shaikh** ✨

---

## 🌟 Overview

GitFactor is a command-line assistant built to make refactoring painless.
It safely cleans up messy codebases by applying small, intelligent refactors — and if you want, it will even commit the changes, create a new branch, push it, and open a pull request for you automatically.

This project was born from a simple reality:

> I write fast, messy code — tightly coupled, zero structure, hard to maintain.

GitFactor is my attempt to fix that… with automation.

---

## 🧠 Why GitFactor?

✔ Built for real-world messy repos
✔ AI-powered but safe — no destructive refactors
✔ Fully automated Git workflow
✔ Beautiful terminal interface
✔ Works with any language or project structure

---

## ✨ Features

### 🤖 AI-Driven Refactoring

* Detects large files, long functions, and confusing names
* Breaks refactors into small, safe steps
* Never changes actual behavior or functionality
* Respects comments, formatting, and modular boundaries

### 🔐 Safe-by-Design

* Works on a **copy** of your project
* Original codebase stays untouched
* No forced pushes or overrides
* Explicit user confirmations before actions

### 🛠 Git Automation

* Create a new branch: `gitfactor_<your_username>`
* Stage and commit refactor changes
* Push automatically
* Open a PR with a clean markdown summary

### 🎨 Beautiful CLI UX

* Rich-colored UI
* ASCII banner
* Loading animations
* Stylish execution logs

---

## 🚀 Installation

### 📦 Requirements

* Python **3.9+**
* `pip`
* Git & GitHub CLI (optional for push/PR mode)

---

### 🔧 Quick Setup

```bash
# Clone the repo
git clone https://github.com/yourusername/gitfactor.git
cd gitfactor

# Install dependencies
pip install -r requirements.txt

# Run the CLI
python git_factor.py
```

---

### Install as a Package (Optional)

```bash
pip install -e .
gitfactor
```

---

## 🔑 API Key Setup

GitFactor uses **Gemini 2.5 Pro**.

When you run it for the first time, you’ll be asked for your API key.

#### Option 1: Enter During Runtime

*(fastest — recommended for first run)*

#### Option 2: Save as Environment Variable

**Mac/Linux:**

```bash
export GEMINI_API_KEY="your_api_key_here"
echo 'export GEMINI_API_KEY="your_api_key_here"' >> ~/.bashrc
```

**Windows PowerShell:**

```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

Get your key → [https://ai.google.dev/](https://ai.google.dev/)

---

## 🎯 Usage

Run:

```bash
python git_factor.py
```

Then pick what GitFactor should do:

| Mode                              | Action                                            |
| --------------------------------- | ------------------------------------------------- |
| 🧹 Refactor Only                  | Just cleans and restructures your code            |
| 🧹➕📤 Refactor + Push             | Creates new branch + commit + push                |
| 🧹➕📤📝 Refactor + Push + Auto PR | Full automation — including pull request creation |

---

## 🔄 What Happens Behind the Scenes

1. Detects current project folder
2. Creates a duplicate: `project_copy/`
3. Scans for refactoring opportunities
4. Applies small, incremental fixes
5. (Optional) Commits + pushes + opens PR
6. Stops when done with:

```
__TASK_COMPLETED__
```

---

## 📝 Example Session

```
🤖 Starting GitFactor...
✔ Gemini key loaded
📁 Creating safe project copy...
🧠 Scanning codebase...
🔧 Refactor Step 1: Extracting repeated logic from utils.py
✍️ Writing changes...
📦 Commit created
⬆️ Branch gitfactor_ayaan pushed successfully
📬 Pull request created
🎉 All done!
```

---

## 📚 Tech Stack

* **Python**
* **LangChain (Tool Calling)**
* **Gemini 2.5 Pro**
* **Rich**
* **InquirerPy**
* **GitHub CLI + Git**
* **Subprocess + OS APIs**

---

## 🧩 Roadmap

* [ ] Add support for test execution
* [ ] Add preview mode (diff before apply)
* [ ] VSCode integration
* [ ] Undo mode

---

## 🐛 Troubleshooting

| Issue               | Fix                                               |
| ------------------- | ------------------------------------------------- |
| "Git not found"     | Install Git & restart terminal                    |
| "gh not installed"  | Install GitHub CLI and authenticate               |
| Command errors      | Run terminal as admin or grant folder permissions |
| Gemini key rejected | Recheck for spaces or expired key                 |

---

## 🤝 Contributions

PRs, ideas, and feedback welcome — especially from devs who, like me, sometimes code first and clean later 😄

---

## 🧡 Closing Note

GitFactor isn’t about replacing developers — it’s about making refactoring less painful and more habitual.

If you also ship fast and clean later — this is for you.

---

### ⭐ If you like it, drop a star — that keeps me motivated.

---
