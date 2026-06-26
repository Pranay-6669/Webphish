# 🐙 GitHub Setup & Upload Guide

This guide describes how to push this project to your GitHub account to showcase it in your portfolio or resume.

---

## 🛠️ Step 1: Initialize Git Locally

Open your terminal in the project root directory (`c:/Users/Lenovo/Downloads/webphish`) and initialize git:

```bash
git init
```

---

## 📝 Step 2: Create a `.gitignore` File

Create a `.gitignore` file to ensure large or system-specific files are not tracked by Git. 

Create a file named `.gitignore` at the root of the project with the following contents:

```text
# Python virtual environments
venv/
.venv/
env/

# Python execution caches
__pycache__/
*.pyc
*.pyo
*.pyd
.pytest_cache/

# Jupyter Notebook checkpoints
.ipynb_checkpoints/

# IDE files
.vscode/
.idea/
.gemini/
.agents/

# Temporary directories and local scratchpads
scratch/

# OS-specific files
Thumbs.db
.DS_Store
```

---

## 💾 Step 3: Stage and Commit the Code

1. Add all the project files to git staging:
   ```bash
   git add .
   ```

2. Review which files are being committed (optional):
   ```bash
   git status
   ```

3. Commit the staged files with an explanatory message:
   ```bash
   git commit -m "feat: complete end-to-end ML phishing website detection project"
   ```

---

## 🌐 Step 4: Create a Repository on GitHub

1. Go to [GitHub.com](https://github.com/) and sign in.
2. Click the **+** icon in the upper-right corner and select **New repository**.
3. Fill in the repository details:
   * **Repository Name:** `ml-phishing-detection`
   * **Description:** `An end-to-end ML phishing website classification system built with FastAPI, Streamlit, and Scikit-learn.`
   * **Visibility:** Choose **Public** so others (including recruiters) can view your project.
   * **Initialize this repository with:** Leave "Add a README", "Add .gitignore", and "Choose a license" **UNCHECKED** (we have already created them locally).
4. Click **Create repository**.

---

## 📡 Step 5: Link Local Repo and Push

GitHub will display a setup page showing the remote commands. Run the following commands in your local terminal:

1. **Rename the default branch** (standard is `main`):
   ```bash
   git branch -M main
   ```

2. **Add the remote origin** (replace with your repository's HTTPS link):
   ```bash
   git remote add origin https://github.com/your-username/ml-phishing-detection.git
   ```

3. **Push the code to GitHub:**
   ```bash
   git push -u origin main
   ```

---

## 💡 How to Explain this Git Setup in Viva/Interviews

Recruiters or college examiners might ask:
* **Q: Why do we need a `.gitignore` file?**
  * *A:* We use a `.gitignore` file to tell Git to ignore files that are auto-generated, binary cache dependencies (like `__pycache__`), virtual environments, or specific user-config files. Uploading these bloated folders increases repository size unnecessarily and causes conflicts when other developers download the code.
* **Q: What does the command `git push -u origin main` do?**
  * *A:* It pushes the commits from the local `main` branch to the remote repository (`origin`) and sets the default tracking branch (`-u`). Future pushes only require typing `git push`.
