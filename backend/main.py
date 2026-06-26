import os
import sys
import json
import logging
import pandas as pd
import numpy as np
import joblib
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List

# Add parent directory to path so we can import utils
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils import extract_url_features

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title="Phishing Website Detection API",
    description="A FastAPI backend to predict whether a website is Legitimate or Phishing using an optimized Random Forest classifier.",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for models and data
model = None
feature_metadata = None
dataset_lookup = {}

# Define paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "model", "model.pkl")
METADATA_PATH = os.path.join(BASE_DIR, "model", "feature_metadata.json")
DATASET_PATH = os.path.join(BASE_DIR, "data", "dataset_phishing.csv")

@app.on_event("startup")
def startup_event():
    global model, feature_metadata, dataset_lookup
    logger.info("Initializing API and loading resources...")
    
    # 1. Load trained Random Forest model
    if os.path.exists(MODEL_PATH):
        try:
            model = joblib.load(MODEL_PATH)
            logger.info("Machine Learning model loaded successfully.")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise RuntimeError(f"Could not load ML model from {MODEL_PATH}")
    else:
        logger.error(f"Model file not found at {MODEL_PATH}")
        raise FileNotFoundError(f"Model file not found at {MODEL_PATH}")

    # 2. Load feature metadata (feature order and medians)
    if os.path.exists(METADATA_PATH):
        try:
            with open(METADATA_PATH, "r") as f:
                feature_metadata = json.load(f)
            logger.info("Feature metadata loaded successfully.")
        except Exception as e:
            logger.error(f"Error loading metadata: {e}")
            raise RuntimeError(f"Could not load feature metadata from {METADATA_PATH}")
    else:
        logger.error(f"Metadata file not found at {METADATA_PATH}")
        raise FileNotFoundError(f"Metadata file not found at {METADATA_PATH}")

    # 3. Build a lookup index of the dataset to resolve full features for existing URLs
    if os.path.exists(DATASET_PATH):
        try:
            logger.info("Indexing dataset for rapid feature lookup...")
            # Read only 'url', 'status' and numerical columns
            df = pd.read_csv(DATASET_PATH)
            # Create a dictionary mapping url -> full feature dict
            for idx, row in df.iterrows():
                url_val = row['url']
                # Store full features excluding url and status
                feature_dict = row.drop(['url', 'status']).to_dict()
                dataset_lookup[url_val] = feature_dict
            logger.info(f"Indexed {len(dataset_lookup)} URLs from the dataset.")
        except Exception as e:
            logger.warning(f"Failed to load dataset lookup index: {e}. Custom URL heuristics will be active.")
    else:
        logger.warning("Original dataset CSV not found. Heuristic extraction will serve all custom URLs.")

# Pydantic models for validation
class PredictRequest(BaseModel):
    url: str = Field(..., description="The URL of the website to analyze.", example="http://paypal-security-update.com")
    features: Optional[Dict[str, float]] = Field(None, description="Predefined custom features if URL extraction is bypassed.")

class PredictResponse(BaseModel):
    url: str = Field(..., description="The evaluated URL.")
    status: str = Field(..., description="The final classification: 'phishing' or 'legitimate'.")
    probability: float = Field(..., description="The model's probability of the website being phishing (value between 0.0 and 1.0).")
    lookup_successful: bool = Field(..., description="Indicates if the URL was found in our database index (True) or extracted via heuristics (False).")
    extracted_features: Dict[str, float] = Field(..., description="The numerical features passed to the model.")

@app.get("/")
def read_root():
    return {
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

@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    global model, feature_metadata, dataset_lookup
    
    if model is None or feature_metadata is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model or feature metadata is not initialized."
        )
    
    url = request.url.strip()
    if not url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="URL string cannot be empty."
        )

    features = None
    lookup_successful = False

    # Scenario 1: Pre-extracted features provided in request
    if request.features:
        features = request.features
        lookup_successful = True
        logger.info(f"Using pre-extracted features for URL: {url}")

    # Scenario 2: URL exists in our indexed dataset database
    elif url in dataset_lookup:
        features = dataset_lookup[url]
        lookup_successful = True
        logger.info(f"URL found in database index: {url}")
    
    # Scenario 3: Custom URL, run heuristic extraction
    else:
        logger.info(f"URL not in database. Running heuristic extraction: {url}")
        try:
            features = extract_url_features(url, feature_metadata["medians"])
        except Exception as e:
            logger.error(f"Feature extraction failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to extract features from URL: {str(e)}"
            )

    # 4. Verify all features are present and order them correctly
    ordered_features = []
    missing_features = []
    
    for f_name in feature_metadata["features"]:
        if f_name in features:
            ordered_features.append(features[f_name])
        else:
            missing_features.append(f_name)
            # Impute if somehow missing
            ordered_features.append(feature_metadata["medians"].get(f_name, 0.0))

    if missing_features:
        logger.warning(f"Missing features imputed: {missing_features}")

    # 5. Model Inference
    try:
        features_array = np.array(ordered_features).reshape(1, -1)
        
        # Binary prediction (0 = Legitimate, 1 = Phishing)
        prediction_val = int(model.predict(features_array)[0])
        pred_label = "phishing" if prediction_val == 1 else "legitimate"
        
        # Calculate probabilities
        probabilities = model.predict_proba(features_array)[0]
        # Probability of phishing (class 1)
        phishing_prob = float(probabilities[1])
        
        logger.info(f"Prediction for '{url}': {pred_label} (Prob: {phishing_prob:.4f})")
        
        return PredictResponse(
            url=url,
            status=pred_label,
            probability=phishing_prob,
            lookup_successful=lookup_successful,
            extracted_features=features
        )
    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inference engine failure: {str(e)}"
        )

# Main entry point to run with python directly (for testing)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
