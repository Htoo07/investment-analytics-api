from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import pandas as pd
import sqlite3
from datetime import datetime
import os

# 1. Initialize FastAPI App
app = FastAPI(title="Investment Analytics API", description="AI-powered Property ROI Predictor")

# 2. Define Data Schema (Input Validation)
class PropertyInput(BaseModel):
    sqft: float
    bedrooms: int
    dist_km: float
    age: int

# 3. Database Setup (SQLite)
DB_NAME = "predictions.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sqft REAL,
            bedrooms INTEGER,
            dist_km REAL,
            age INTEGER,
            predicted_price REAL,
            timestamp TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Run DB initialization on startup
init_db()

# 4. Load the Machine Learning Model
MODEL_PATH = 'property_model.pkl'

if os.path.exists(MODEL_PATH):
    model = joblib.load(MODEL_PATH)
else:
    # This ensures your app doesn't crash if you haven't run train_model.py yet
    model = None
    print("⚠️ WARNING: property_model.pkl not found. Please run train_model.py first.")

# 5. API Routes
@app.get("/")
def home():
    return {
        "status": "Online", 
        "model_loaded": model is not None,
        "message": "Welcome to the Investment Analytics API"
    }

@app.post("/predict")
def predict_price(data: PropertyInput):
    """Predicts property price and saves the result to the database."""
    if model is None:
        raise HTTPException(status_code=500, detail="ML Model not found.")
    
    # 1. Prediction logic
    input_df = pd.DataFrame([data.dict()])
    prediction = model.predict(input_df)[0]
    final_price = round(float(prediction), 2)
    
    # 2. Database logic
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO history (sqft, bedrooms, dist_km, age, predicted_price, timestamp) 
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (data.sqft, data.bedrooms, data.dist_km, data.age, final_price, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Database Error: {e}")

    # 3. The Return (This is what you see in the Response Body)
    return {
        "predicted_price": final_price,
        "currency": "SGD",
        "features_received": data.dict(),
        "timestamp": datetime.now().isoformat()
    }

@app.get("/history")
def get_history():
    conn = sqlite3.connect(DB_NAME)
    # Use row_factory to return results as dictionaries
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM history ORDER BY id DESC LIMIT 10")
    rows = cursor.fetchall()
    conn.close()
    
    return {"recent_predictions": [dict(row) for row in rows]}