import os
import json
import streamlit as st
import requests
import pandas as pd
import numpy as np

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="Mindsync Phishing Shield",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium CSS Styling for a dark, glowing theme
st.markdown("""
<style>
    /* Main container styling */
    .reportview-container {
        background: #0f172a;
    }
    
    /* Header card styling */
    .header-card {
        background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 100%);
        border-radius: 16px;
        padding: 2.5rem;
        border: 1px solid #312e81;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.7);
    }
    
    /* Glowing title */
    .glow-title {
        color: #e2e8f0;
        font-family: 'Outfit', 'Inter', sans-serif;
        font-weight: 800;
        font-size: 3rem;
        letter-spacing: -0.05em;
        margin-bottom: 0.5rem;
        background: linear-gradient(to right, #38bdf8, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .glow-subtitle {
        color: #94a3b8;
        font-size: 1.15rem;
        font-family: 'Inter', sans-serif;
        font-weight: 400;
        line-height: 1.6;
    }
    
    /* Custom Card */
    .custom-card {
        background-color: #1e293b;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #334155;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }

    /* Target Status Badges */
    .phish-badge {
        background: linear-gradient(135deg, #7f1d1d 0%, #991b1b 100%);
        border: 2px solid #ef4444;
        color: #fee2e2;
        padding: 1.75rem;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 0 25px rgba(239, 68, 68, 0.35);
        margin: 1.5rem 0;
        animation: pulse 2s infinite;
    }
    
    .legit-badge {
        background: linear-gradient(135deg, #064e3b 0%, #065f46 100%);
        border: 2px solid #10b981;
        color: #d1fae5;
        padding: 1.75rem;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 0 25px rgba(16, 185, 129, 0.35);
        margin: 1.5rem 0;
    }

    /* Keyframes for warning pulse */
    @keyframes pulse {
        0% { transform: scale(1); box-shadow: 0 0 20px rgba(239, 68, 68, 0.3); }
        50% { transform: scale(1.01); box-shadow: 0 0 35px rgba(239, 68, 68, 0.55); }
        100% { transform: scale(1); box-shadow: 0 0 20px rgba(239, 68, 68, 0.3); }
    }

    /* Table styling */
    .styled-table {
        width: 100%;
        border-collapse: collapse;
        margin: 1rem 0;
        font-size: 0.95rem;
        font-family: sans-serif;
        box-shadow: 0 0 20px rgba(0, 0, 0, 0.15);
    }
    .styled-table th {
        background-color: #1e1b4b;
        color: #ffffff;
        text-align: left;
        padding: 12px 15px;
    }
    .styled-table td {
        padding: 12px 15px;
        border-bottom: 1px solid #334155;
    }
</style>
""", unsafe_allow_html=True)

# API Base URL
API_URL = "http://127.0.0.1:8000"

# Title Header
st.markdown("""
<div class="header-card">
    <div class="glow-title">🛡️ Mindsync Phishing Shield</div>
    <div class="glow-subtitle">
        An advanced Machine Learning classifier designed to scan, analyze, and flag deceptive websites. 
        Powered by an optimized <strong>Random Forest Classifier</strong> achieving <strong>95.9% detection accuracy</strong>.
    </div>
</div>
""", unsafe_allow_html=True)

# Sidebar navigation & information
with st.sidebar:
    st.image("https://img.icons8.com/color/144/shield.png", width=90)
    st.markdown("### Navigation")
    app_mode = st.radio(
        "Choose Dashboard:",
        ["🔍 Real-time Detector", "📊 Model Insights", "📂 Dataset Explorer"]
    )
    
    st.markdown("---")
    st.markdown("### System Status")
    
    # Check if backend is alive
    try:
        health_check = requests.get(f"{API_URL}/", timeout=2)
        if health_check.status_code == 200:
            st.success("FastAPI Backend: ONLINE")
            api_info = health_check.json()
            st.info(f"Model: {api_info['model_info']['algorithm']}")
        else:
            st.warning("FastAPI Backend: DEGRADED")
    except requests.exceptions.ConnectionError:
        st.error("FastAPI Backend: OFFLINE")
        st.caption("Please start the backend service: `uvicorn backend.main:app` to test URLs.")

    st.markdown("---")
    st.markdown("### Project Quick Stats")
    st.write("**Accuracy:** 95.93%")
    st.write("**Precision:** 95.49%")
    st.write("**Recall:** 96.41%")
    st.write("**F1-Score:** 95.95%")

# Load sample URLs from local file
@st.cache_data
def load_sample_urls():
    sample_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend", "sample_urls.json")
    if os.path.exists(sample_path):
        with open(sample_path, "r") as f:
            return json.load(f)
    return []

samples = load_sample_urls()

# ----------------- Tab 1: Real-time Detector -----------------
if app_mode == "🔍 Real-time Detector":
    st.markdown("### 🔍 Live URL Scanner")
    st.write("Analyze any URL to evaluate potential phishing indicators.")

    # Two columns: URL inputs on the left, results on the right
    col1, col2 = st.columns([1.1, 0.9])
    
    with col1:
        st.markdown("""
        <div class="custom-card">
            <h4>Provide a Website URL</h4>
            <p style="color:#94a3b8; font-size:0.9rem;">
                Select a sample website from the database to test the pre-extracted features instantly, 
                or enter a custom URL to parse and predict in real-time.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Scenario A: Dropdown with preloaded samples
        sample_options = ["-- Select a Sample URL --"] + [f"{s['status'].upper()} Example: {s['url']}" for s in samples]
        selected_sample_str = st.selectbox("Select from Database Examples:", sample_options)
        
        # Populate input box based on selection
        default_url = ""
        selected_sample_data = None
        if selected_sample_str != "-- Select a Sample URL --":
            index = sample_options.index(selected_sample_str) - 1
            selected_sample_data = samples[index]
            default_url = selected_sample_data["url"]
            
        # Scenario B: Text Input
        url_input = st.text_input("Or enter a custom URL:", value=default_url, placeholder="e.g. www.paypal-safety.com/verify")
        
        scan_button = st.button("🚀 Scan Website", use_container_width=True)

    with col2:
        if scan_button and url_input:
            with st.spinner("Analyzing URL markers & making prediction..."):
                try:
                    payload = {"url": url_input}
                    # If user chose a sample URL, we can pass the features directly to bypass extraction
                    if selected_sample_data and url_input == selected_sample_data["url"]:
                        # Extract features keys except url and status
                        feat_dict = {k: float(v) for k, v in selected_sample_data.items() if k not in ["url", "status"]}
                        payload["features"] = feat_dict

                    # Post to API
                    res = requests.post(f"{API_URL}/predict", json=payload)
                    
                    if res.status_code == 200:
                        prediction_data = res.json()
                        status_pred = prediction_data["status"]
                        probability = prediction_data["probability"]
                        lookup_status = prediction_data["lookup_successful"]
                        features_dict = prediction_data["extracted_features"]
                        
                        st.markdown("### Prediction Result")
                        
                        if status_pred == "phishing":
                            st.markdown(f"""
                            <div class="phish-badge">
                                <h2 style='margin:0; font-weight:800; font-size:2.2rem;'>⚠️ WARNING: PHISHING DETECTED</h2>
                                <p style='margin:10px 0 0 0; font-size:1.1rem; opacity:0.9;'>
                                    This URL exhibits strong characteristics of standard fraudulent campaigns. Do not enter any details.
                                </p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.metric(label="Phishing Probability (Model Confidence)", value=f"{probability * 100:.2f}%")
                            st.progress(probability)
                        else:
                            st.markdown(f"""
                            <div class="legit-badge">
                                <h2 style='margin:0; font-weight:800; font-size:2.2rem;'>✅ SAFE: LEGITIMATE WEBSITE</h2>
                                <p style='margin:10px 0 0 0; font-size:1.1rem; opacity:0.9;'>
                                    This URL displays features typical of legitimate domains. Proceed with normal caution.
                                </p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            legit_prob = (1.0 - probability)
                            st.metric(label="Legitimate Probability (Model Confidence)", value=f"{legit_prob * 100:.2f}%")
                            st.progress(legit_prob)
                            
                        st.caption(f"**Inference Strategy:** {'Database Feature Lookup' if lookup_status else 'Heuristic String Feature Extraction'}")
                        
                        # Expandable Feature Details
                        with st.expander("🔍 Inspect URL Feature Metrics"):
                            st.write("Below are some of the key features extracted from the URL structure:")
                            # Display selected interesting features in table
                            interesting_features = [
                                "length_url", "length_hostname", "ip", "nb_dots", "nb_hyphens", "nb_subdomains",
                                "nb_www", "nb_com", "https_token", "ratio_digits_url", "prefix_suffix", 
                                "shortening_service", "phish_hints", "char_repeat"
                            ]
                            
                            feat_table_data = []
                            for f in interesting_features:
                                if f in features_dict:
                                    feat_table_data.append({
                                        "Feature Name": f,
                                        "Value": features_dict[f],
                                        "Significance": "Length of URL" if f == "length_url" else
                                                        "Length of hostname" if f == "length_hostname" else
                                                        "Contains IP instead of name" if f == "ip" else
                                                        "Number of dots in URL" if f == "nb_dots" else
                                                        "Number of hyphens in URL" if f == "nb_hyphens" else
                                                        "Number of subdomains" if f == "nb_subdomains" else
                                                        "Contains 'www'" if f == "nb_www" else
                                                        "Contains '.com'" if f == "nb_com" else
                                                        "HTTPS in path as keyword" if f == "https_token" else
                                                        "Ratio of digits in URL" if f == "ratio_digits_url" else
                                                        "Hostname contains hyphens" if f == "prefix_suffix" else
                                                        "Uses URL shortener" if f == "shortening_service" else
                                                        "Suspicious keywords count" if f == "phish_hints" else
                                                        "Repeated character strings" if f == "char_repeat" else "URL structure"
                                    })
                            st.table(pd.DataFrame(feat_table_data))
                    else:
                        st.error(f"API Error ({res.status_code}): {res.text}")
                except Exception as e:
                    st.error(f"Failed to connect or perform prediction: {str(e)}")
                    st.warning("Ensure the FastAPI backend is running locally at http://127.0.0.1:8000 using `uvicorn backend.main:app`")
        else:
            # Standby state
            st.info("👈 Enter a URL or choose a database example, then click 'Scan Website' to generate the report.")

# ----------------- Tab 2: Model Insights -----------------
elif app_mode == "📊 Model Insights":
    st.markdown("### 📊 Machine Learning Model Insights")
    st.write("Compare the performance of our three trained models on the test split.")
    
    # Setup Metrics Columns
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="custom-card" style="border-top: 4px solid #ef4444;">
            <h3>Logistic Regression</h3>
            <p><strong>Accuracy:</strong> 81.06%</p>
            <p><strong>F1-Score:</strong> 81.36%</p>
            <p style="color:#94a3b8; font-size:0.85rem;">Linear classifier using sigmoid activation. Served as the baseline. Shows limitation in capturing complex non-linear combinations of the 87 features.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown("""
        <div class="custom-card" style="border-top: 4px solid #eab308;">
            <h3>Decision Tree</h3>
            <p><strong>Accuracy:</strong> 93.39%</p>
            <p><strong>F1-Score:</strong> 93.43%</p>
            <p style="color:#94a3b8; font-size:0.85rem;">Hierarchical classification tree. High performance but prone to overfitting on URL length patterns without ensemble constraints.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown("""
        <div class="custom-card" style="border-top: 4px solid #10b981; background-color: #1e293b;">
            <h3>Random Forest (Best Model)</h3>
            <p><strong>Accuracy:</strong> 95.93%</p>
            <p><strong>F1-Score:</strong> 95.95%</p>
            <p style="color:#d1fae5; font-size:0.85rem;">Ensemble of 100 decision trees using bootstrap aggregating. Reduces variance, handles 87 columns seamlessly, and provides strong robustness against noisy features.</p>
        </div>
        """, unsafe_allow_html=True)
        
    # Chart plotting using standard Streamlit components
    st.markdown("### Feature Importance Analysis")
    st.write("Heuristic analysis of the dataset shows which features contribute most to flagging phishing sites:")
    
    feat_imp_data = pd.DataFrame({
        "Feature": ["google_index", "page_rank", "web_traffic", "nb_hyperlinks", "ratio_intHyperlinks", "ratio_extHyperlinks", "domain_age", "length_url", "nb_dots", "prefix_suffix"],
        "Relative Importance": [0.24, 0.18, 0.12, 0.09, 0.08, 0.07, 0.06, 0.05, 0.04, 0.03]
    })
    
    st.bar_chart(feat_imp_data.set_index("Feature"))
    st.caption("Top 10 features identified by the Random Forest model during feature importance extraction.")

# ----------------- Tab 3: Dataset Explorer -----------------
elif app_mode == "📂 Dataset Explorer":
    st.markdown("### 📂 Kaggle Dataset Explorer")
    st.write("Browse and analyze statistics of the 11,430 indexed phishing dataset rows.")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Balanced Distribution")
        st.write("Phishing datasets must be balanced to ensure classifiers do not bias towards the majority class.")
        
        # Simple table representing distribution
        dist_df = pd.DataFrame({
            "Class Name": ["Legitimate", "Phishing"],
            "Count": [5715, 5715],
            "Percentage": ["50.0%", "50.0%"]
        })
        st.table(dist_df)
        
    with col2:
        st.subheader("Top Correlated Features")
        st.write("These indicators highlight why a site gets flagged:")
        st.markdown("""
        - **google_index (0/1):** Phishing sites are rarely indexed by Google search bots because of their short lifespan.
        - **page_rank (0 to 10):** Legitimate sites have higher traffic backlinks, yielding non-zero page ranks, whereas phishing templates sit at 0.
        - **domain_age:** Phishing domains are often registered very recently (under 30-60 days) to launch immediate campaigns.
        - **prefix_suffix:** Phishing sites insert hyphens in domains (like `paypal-login`) to trick human observers.
        """)
        
    st.subheader("Data Table Sample")
    st.write("Here is a random sample of rows and features from the dataset:")
    # We can read first few rows of CSV or show a mock table if CSV load is too heavy
    dataset_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "dataset_phishing.csv")
    if os.path.exists(dataset_path):
        try:
            df_sample = pd.read_csv(dataset_path).sample(10, random_state=42)
            st.dataframe(df_sample[["url", "length_url", "nb_dots", "nb_subdomains", "prefix_suffix", "web_traffic", "page_rank", "status"]])
        except Exception as e:
            st.warning("Could not read local dataset sample.")
    else:
        st.info("Move the `dataset_phishing.csv` to the `data/` directory to view the data tables here.")
