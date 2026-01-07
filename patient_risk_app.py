# ============================================================
# PATIENT RISK CHECKER - FastAPI Backend
# ============================================================
# This app predicts patient health risk (Low/Medium/High)
# based on simple health parameters like age, blood pressure, etc.
# 
# DISCLAIMER: This is for EDUCATIONAL purposes only - NOT medical advice!
# ============================================================

# Step 1: Import required libraries
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Step 2: Create the FastAPI app
app = FastAPI()

# Step 3: Allow frontend to connect (CORS settings)
# This lets our HTML page talk to this Python server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all websites to connect
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# Step 4: Define what data we expect from the user
# This is like a form structure - telling Python what fields to expect
class PatientData(BaseModel):
    name: str           # Patient's name
    age: int            # Patient's age in years
    blood_pressure: int # Blood pressure (systolic, e.g., 120)
    sugar_level: int    # Blood sugar level (mg/dL)
    heart_rate: int     # Heart rate (beats per minute)
    bmi: float          # Body Mass Index


# ============================================================
# SIMPLE TRAINING DATA (for demonstration)
# In real projects, this would come from a database or CSV file
# ============================================================
# Format: (age, bp, sugar, heart_rate, bmi, risk_score)
# risk_score: 0-3 = Low, 4-6 = Medium, 7+ = High

TRAINING_DATA = [
    # Young healthy patients (low risk)
    {"age": 25, "bp": 110, "sugar": 90, "hr": 70, "bmi": 22.0, "risk": "Low"},
    {"age": 30, "bp": 115, "sugar": 95, "hr": 72, "bmi": 23.5, "risk": "Low"},
    {"age": 28, "bp": 118, "sugar": 88, "hr": 68, "bmi": 21.0, "risk": "Low"},
    
    # Middle-aged with some issues (medium risk)
    {"age": 45, "bp": 135, "sugar": 140, "hr": 82, "bmi": 27.0, "risk": "Medium"},
    {"age": 50, "bp": 140, "sugar": 150, "hr": 85, "bmi": 28.5, "risk": "Medium"},
    {"age": 48, "bp": 138, "sugar": 145, "hr": 80, "bmi": 26.0, "risk": "Medium"},
    
    # Elderly or unhealthy patients (high risk)
    {"age": 65, "bp": 160, "sugar": 200, "hr": 95, "bmi": 32.0, "risk": "High"},
    {"age": 70, "bp": 170, "sugar": 220, "hr": 100, "bmi": 35.0, "risk": "High"},
    {"age": 68, "bp": 165, "sugar": 210, "hr": 98, "bmi": 33.0, "risk": "High"},
]


def calculate_risk_score(age, blood_pressure, sugar_level, heart_rate, bmi):
    """
    Calculate a simple risk score based on patient data.
    
    This function uses SIMPLE RULES (not complex ML):
    - Each parameter adds points to the risk score
    - Higher score = higher risk
    
    Returns: total risk score (0-10 range approximately)
    """
    
    score = 0  # Start with zero risk
    
    # ----- AGE SCORING -----
    # Older people have higher health risks
    if age < 30:
        score += 0  # Young = no extra risk
    elif age < 50:
        score += 1  # Middle age = small risk
    elif age < 65:
        score += 2  # Senior = medium risk
    else:
        score += 3  # Elderly = higher risk
    
    # ----- BLOOD PRESSURE SCORING -----
    # Normal BP is around 120, higher is risky
    if blood_pressure < 120:
        score += 0  # Normal
    elif blood_pressure < 140:
        score += 1  # Slightly high
    elif blood_pressure < 160:
        score += 2  # High
    else:
        score += 3  # Very high (dangerous)
    
    # ----- BLOOD SUGAR SCORING -----
    # Normal fasting sugar is 70-100 mg/dL
    if sugar_level < 100:
        score += 0  # Normal
    elif sugar_level < 140:
        score += 1  # Pre-diabetic range
    elif sugar_level < 200:
        score += 2  # Diabetic range
    else:
        score += 3  # Very high (dangerous)
    
    # ----- HEART RATE SCORING -----
    # Normal resting heart rate is 60-100 bpm
    if 60 <= heart_rate <= 100:
        score += 0  # Normal range
    elif heart_rate < 60 or heart_rate <= 110:
        score += 1  # Slightly abnormal
    else:
        score += 2  # Abnormal
    
    # ----- BMI SCORING -----
    # Normal BMI is 18.5 to 24.9
    if 18.5 <= bmi < 25:
        score += 0  # Normal weight
    elif 25 <= bmi < 30:
        score += 1  # Overweight
    elif 30 <= bmi < 35:
        score += 2  # Obese
    else:
        score += 3  # Severely obese
    
    return score


def get_risk_level(score):
    """
    Convert numeric score to risk category.
    
    Simple logic:
    - Score 0-3: Low risk (green)
    - Score 4-6: Medium risk (yellow/orange)
    - Score 7+: High risk (red)
    """
    if score <= 3:
        return "Low"
    elif score <= 6:
        return "Medium"
    else:
        return "High"


def get_health_tips(risk_level, blood_pressure, sugar_level, bmi):
    """
    Give simple health tips based on the patient's condition.
    These are general tips, not medical advice!
    """
    tips = []
    
    # Tips based on blood pressure
    if blood_pressure >= 140:
        tips.append("Consider reducing salt intake for better blood pressure")
    
    # Tips based on sugar level
    if sugar_level >= 140:
        tips.append("Monitor your sugar intake and consider regular exercise")
    
    # Tips based on BMI
    if bmi >= 25:
        tips.append("A balanced diet and regular exercise can help maintain healthy weight")
    
    # General tip based on overall risk
    if risk_level == "High":
        tips.append("Please consult a healthcare professional for a proper checkup")
    elif risk_level == "Medium":
        tips.append("Regular health monitoring is recommended")
    else:
        tips.append("Keep up the good work! Maintain your healthy lifestyle")
    
    return tips


# ============================================================
# API ENDPOINT - This is where the frontend sends data
# ============================================================
@app.post("/predict")
async def predict_risk(patient: PatientData):
    """
    Main function that receives patient data and returns risk prediction.
    
    Steps:
    1. Get patient data from the request
    2. Calculate risk score using our simple formula
    3. Determine risk level (Low/Medium/High)
    4. Generate health tips
    5. Return everything as JSON
    """
    
    # Step 1: Calculate the risk score
    risk_score = calculate_risk_score(
        patient.age,
        patient.blood_pressure,
        patient.sugar_level,
        patient.heart_rate,
        patient.bmi
    )
    
    # Step 2: Get the risk level from score
    risk_level = get_risk_level(risk_score)
    
    # Step 3: Get personalized health tips
    tips = get_health_tips(
        risk_level,
        patient.blood_pressure,
        patient.sugar_level,
        patient.bmi
    )
    
    # Step 4: Return the result as JSON
    # The frontend will read this and show it to the user
    return {
        "patient_name": patient.name,
        "risk_level": risk_level,
        "risk_score": risk_score,
        "max_score": 14,  # Maximum possible score
        "tips": tips
    }


# ============================================================
# Run the server (for testing)
# ============================================================
if __name__ == "__main__":
    import uvicorn
    # Start server on port 8001
    print("Starting Patient Risk Checker on http://localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)
