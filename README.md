# 🛡️ Mindsync Phishing Shield

An end-to-end Machine Learning classification project that detects whether a website is **Legitimate** or **Phishing**. 

This system achieves **95.93% accuracy** and a **95.95% F1-score** using an ensemble **Random Forest Classifier** trained on a balanced dataset of 11,430 website instances. It exposes a production-ready **FastAPI** backend service and integrates an interactive, dark-themed **Streamlit** frontend dashboard for real-time web safety scanning.

---

## 🌟 Resume-Ready Project Description

* **System Design & Machine Learning:** Developed a complete end-to-end machine learning pipeline using **Scikit-learn** and **Python** to classify phishing domains. Handled multi-dimensional feature space (87 structural URL and authority metrics) and compared Logistic Regression (81.0% accuracy), Decision Tree (93.3% accuracy), and Random Forest Classifier (95.9% accuracy).
* **High-Performance Backend:** Engineered a production-ready **FastAPI** API supporting asynchronous requests, request payload validation with **Pydantic**, and CORS. Implemented an in-memory database index to map dataset URLs to their exact high-fidelity features at startup, providing sub-millisecond lookups.
* **Heuristic Feature Extraction:** Designed an automated URL string parser that dynamically extracts structural markers (URL/hostname length, character repetitions, subdomain counts, suspicious domain keywords, TLD placement) and performs median-imputation on page-authority features for new custom domains.
* **Interactive Dashboard:** Built a highly polished **Streamlit** UI featuring dynamic site safety ratings (glowing safety and danger warning cards), an interactive example loader, a live feature breakdown inspector, and model analytics visualizations.

---

## 🏗️ Architecture Workflow

The flow diagram below shows how requests navigate from the Streamlit frontend to the FastAPI machine learning inference service:

```mermaid
graph TD
    A[User visits Streamlit Frontend] --> B[Enter URL / Select Example]
    B --> C{Scan Request Triggered}
    
    C -->|HTTP POST Request| D[FastAPI Backend /predict]
    D --> E{URL in Database Index?}
    
    E -->|Yes| F[Load Original High-Fidelity Features]
    E -->|No| G[Extract Heuristic Features from URL String]
    G --> H[Impute Domain Authority Metrics using Medians]
    
    F --> I[Assemble Feature Array in Sorted Order]
    H --> I
    
    I --> J[Feed Vector to Random Forest Classifier]
    J --> K[Obtain Prediction & Probability Scores]
    
    K -->|HTTP Response JSON| L[Streamlit Display Results]
    L --> M{Website Safe?}
    M -->|Legitimate| N[Display Glowing Green Safety Badge]
    M -->|Phishing| O[Display Pulsing Red Warning Badge]
    L --> P[Expandable Feature Breakdown Table]
```

---

## 📂 Project Structure

```
webphish/
├── data/
│   └── dataset_phishing.csv       # Preprocessed Kaggle Phishing Dataset (11,430 rows)
├── backend/
│   ├── main.py                    # FastAPI server script & API endpoints
│   ├── utils.py                   # Custom URL feature extraction & heuristics
│   ├── requirements.txt           # Backend-specific package requirements
│   └── sample_urls.json           # 10 sample URLs with features for frontend demo
├── frontend/
│   └── app.py                     # Streamlit dashboard application UI
├── model/
│   ├── model.pkl                  # Best Random Forest model binary (Joblib)
│   ├── feature_metadata.json      # Sorted feature names & training median list
│   └── training_results.json      # Saved comparison metrics for trained models
├── notebooks/
│   └── training.ipynb             # Structured Jupyter notebook containing EDA & training
└── requirements.txt               # Root-level unified python dependencies
```

---

## 🚀 Local Installation & Quick Start

### Prerequisites
Make sure you have **Python 3.8+** installed.

### 1. Clone or Open Workspace
Open a terminal in the project directory:
```bash
cd c:/Users/Lenovo/Downloads/webphish
```

### 2. Install Unified Dependencies
Install the required packages in your python environment:
```bash
pip install -r requirements.txt
```

### 3. Run the FastAPI Backend
Start the backend server on `localhost:8000`:
```bash
python backend/main.py
```
* Or run using uvicorn directly: `uvicorn backend.main:app --reload --port 8000`
* Access the interactive API Swagger docs at: **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**

### 4. Run the Streamlit Frontend
Open a new terminal session and launch the user interface:
```bash
streamlit run frontend/app.py
```
* The web app will launch automatically in your browser at **[http://localhost:8501](http://localhost:8501)**.

---

## 📡 API Usage & Documentation

### 1. Check Service Status
* **Endpoint:** `GET /`
* **Response:**
  ```json
  {
    "status": "healthy",
    "project": "Phishing Website Detection System",
    "description": "Predict whether a website is Legitimate or Phishing using an optimized Random Forest classifier.",
    "model_info": {
      "algorithm": "Random Forest Classifier",
      "accuracy_achieved": 0.9593,
      "f1_score_achieved": 0.9595,
      "total_features": 87
    },
    "endpoints": {
      "swagger_docs": "/docs",
      "redoc_docs": "/redoc",
      "prediction": "/predict [POST]"
    }
  }
  ```

### 2. Classify URL / Predict
* **Endpoint:** `POST /predict`
* **Request Header:** `Content-Type: application/json`
* **Request Body (Custom URL):**
  ```json
  {
    "url": "http://paypal-verify-secure-login.com"
  }
  ```
* **Response:**
  ```json
  {
    "url": "http://paypal-verify-secure-login.com",
    "status": "phishing",
    "probability": 0.88,
    "lookup_successful": false,
    "extracted_features": {
      "length_url": 37,
      "length_hostname": 30,
      "ip": 0,
      "nb_dots": 1,
      "nb_hyphens": 3,
      "nb_at": 0,
      "nb_subdomains": 1,
      "phish_hints": 3,
      ...
    }
  }
  ```

---

## 🌐 Deployment Instructions

### A. Backend Deployment: FastAPI on Render (Free Tier)
1. **Prepare Code:** Create a free account at [Render](https://render.com/).
2. **Connect Repository:** Link your GitHub repository to Render.
3. **Create Web Service:**
   * Select **Web Service** in Render dashboard.
   * Connect your repo.
   * Configure settings:
     * **Name:** `phishing-detection-api`
     * **Environment:** `Python`
     * **Build Command:** `pip install -r backend/requirements.txt`
     * **Start Command:** `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   * Click **Deploy Web Service**.
4. **Update Frontend API URL:** Once deployed, Render provides a URL (e.g. `https://phishing-detection-api.onrender.com`). In `frontend/app.py`, change `API_URL = "http://127.0.0.1:8000"` to your Render URL.

### B. Frontend Deployment: Streamlit Community Cloud
1. **GitHub Upload:** Push your code to a public GitHub repository (see steps below).
2. **Deploy on Streamlit Cloud:**
   * Sign in to [Streamlit Share](https://share.streamlit.io/) using GitHub.
   * Click **New App**.
   * Fill in your repository details:
     * **Repository:** `username/repository-name`
     * **Branch:** `main`
     * **Main file path:** `frontend/app.py`
   * Click **Deploy!**
   * Streamlit will automatically read the root-level `requirements.txt` and launch your dashboard globally.

---

## 🐙 GitHub Upload Guide

Run the following commands in your terminal to initialize and upload this project to GitHub:

1. **Initialize Git Repository:**
   ```bash
   git init
   ```

2. **Create a `.gitignore` File:**
   Create a `.gitignore` file to prevent uploading binary virtual environments, cache, and large lookup outputs:
   ```text
   __pycache__/
   .ipynb_checkpoints/
   .agents/
   venv/
   .env
   .gemini/
   scratch/
   ```

3. **Stage and Commit Files:**
   ```bash
   git add .
   git commit -m "Initial commit: ML Phishing Website Detection complete project"
   ```

4. **Create a Repository on GitHub:**
   * Go to [GitHub](https://github.com/) and create a new repository (e.g., `web-phishing-detector`).
   * Do **not** initialize it with a README, license, or gitignore.

5. **Link and Push:**
   ```bash
   git remote add origin https://github.com/your-username/your-repo-name.git
   git branch -M main
   git push -u origin main
   ```
