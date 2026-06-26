# 📡 Deployment Guide: Phishing Website Detection System

This guide walks you through deploying the FastAPI backend and Streamlit frontend to cloud platforms so they can be accessed from anywhere.

---

## 🖥️ Part 1: Deploying FastAPI Backend on Render

Render is a cloud hosting platform that provides a generous free tier for hosting web services. We will deploy the FastAPI backend there.

### Step 1: Create a Render Account
1. Visit [Render.com](https://render.com/) and click **Sign Up**.
2. Sign in using your GitHub account (this makes connecting repository simple).

### Step 2: Configure settings on Render
1. From the Render Dashboard, click the blue **New +** button in the top right corner.
2. Select **Web Service** from the drop-down menu.
3. Link your GitHub account and select your project repository.
4. Fill out the configuration fields:
   * **Name:** `phishing-website-detection-api` (or any unique name).
   * **Region:** Choose the region closest to you (e.g., Oregon (US West) or Frankfurt (EU Central)).
   * **Branch:** `main` (or the branch you pushed your code to).
   * **Runtime:** `Python`
   * **Build Command:** `pip install -r backend/requirements.txt`
   * **Start Command:** `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   * **Instance Type:** Select the **Free** tier.
5. Click **Deploy Web Service** at the bottom of the page.

### Step 3: Verify Backend Deployment
Render will build the dependencies and start the uvicorn service. After 2–3 minutes, the status will change to **Live**.
* Render will provide a public URL like: `https://phishing-website-detection-api.onrender.com`
* Test it by opening `https://your-app-name.onrender.com/docs` in your browser. You should see the interactive Swagger UI!

---

## 🎨 Part 2: Linking Frontend to Deployed Backend

Before deploying the frontend, we must configure it to point to our newly deployed Render backend rather than `localhost:8000`.

1. Open [frontend/app.py](file:///c:/Users/Lenovo/Downloads/webphish/frontend/app.py) in your editor.
2. Find the line:
   ```python
   API_URL = "http://127.0.0.1:8000"
   ```
3. Replace it with your deployed Render service URL:
   ```python
   API_URL = "https://phishing-website-detection-api.onrender.com"
   ```
4. Save the file.
5. Commit and push the changes to GitHub:
   ```bash
   git add frontend/app.py
   git commit -m "Update API endpoint to deployed Render URL"
   git push origin main
   ```

---

## 🛡️ Part 3: Deploying Streamlit Frontend on Streamlit Community Cloud

Streamlit Community Cloud is a free hosting service designed specifically to run and share Streamlit applications directly from GitHub.

### Step 1: Log in to Streamlit Share
1. Visit [Streamlit Community Cloud](https://share.streamlit.io/).
2. Click **Connect with GitHub** and authorize Streamlit.

### Step 2: Deploy the Application
1. Once logged in, click **Create app** or **New app** in the top right.
2. In the deployment form, fill in:
   * **Repository:** Select your repository (e.g., `username/web-phishing-detector`).
   * **Branch:** `main`
   * **Main file path:** `frontend/app.py`
3. Click **Deploy!**

### Step 3: Testing the Live Dashboard
Streamlit will launch a container, read the root-level [requirements.txt](file:///c:/Users/Lenovo/Downloads/webphish/requirements.txt) to install packages, and compile your frontend.
* Once the build completes, you will receive a public URL (e.g., `https://web-phishing-detector.streamlit.app/`).
* Open the link, select some example domains, and hit **Scan Website** to test live API communication!

---

## 💡 Interview & Viva Discussion Questions

During interviews, recruiters or examiners might ask:
1. **Q: Why does the Render backend take a few seconds to respond on the first call?**
   * *A:* Render's free tier spins down the web server container if it has been inactive for 15 minutes. The first call spins up the container, taking 30–60 seconds, after which it responds instantly.
2. **Q: How does the frontend handle API failures gracefully?**
   * *A:* The Streamlit application wraps the `requests.post()` call inside a `try-except` block. If the API is unreachable, it outputs a clean, readable error instruction advising the user to check if the FastAPI server is online instead of crashing the UI.
