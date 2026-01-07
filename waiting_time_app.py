# ============================================================
# APPOINTMENT WAITING TIME ESTIMATOR - FastAPI Backend
# ============================================================
# This app estimates how long a patient will wait for their appointment
# based on queue size, doctor availability, and appointment type.
# 
# Simple formula-based estimation for educational purposes!
# ============================================================

# Step 1: Import required libraries
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime

# Step 2: Create the FastAPI app
app = FastAPI()

# Step 3: Allow frontend to connect (CORS settings)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all websites
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Step 4: Define the data structure we expect from the user
class AppointmentData(BaseModel):
    patient_name: str          # Name of the patient
    appointment_type: str      # Type: checkup, emergency, specialist, lab_test
    patients_in_queue: int     # How many patients are waiting
    doctors_available: int     # How many doctors are working
    time_of_day: str          # morning, afternoon, evening


# ============================================================
# TRAINING DATA / REFERENCE DATA
# This data helps us understand average times for different scenarios
# ============================================================

# Average time (in minutes) each appointment type takes
APPOINTMENT_TIMES = {
    "checkup": 15,      # Regular checkup = 15 minutes
    "emergency": 10,    # Emergency = 10 minutes (quick assessment)
    "specialist": 25,   # Specialist visit = 25 minutes
    "lab_test": 20,     # Lab test = 20 minutes
}

# Busy hours multiplier (how crowded the hospital is)
TIME_MULTIPLIERS = {
    "morning": 1.3,     # Morning is busy (30% more wait)
    "afternoon": 1.0,   # Afternoon is normal
    "evening": 0.8,     # Evening is less busy (20% less wait)
}

# Historical queue data (for reference)
SAMPLE_QUEUE_DATA = [
    {"queue": 5, "doctors": 2, "type": "checkup", "actual_wait": 35},
    {"queue": 10, "doctors": 3, "type": "checkup", "actual_wait": 45},
    {"queue": 3, "doctors": 1, "type": "emergency", "actual_wait": 20},
    {"queue": 8, "doctors": 2, "type": "specialist", "actual_wait": 90},
    {"queue": 6, "doctors": 2, "type": "lab_test", "actual_wait": 55},
]


def calculate_waiting_time(patients_in_queue, doctors_available, appointment_type, time_of_day):
    """
    Calculate estimated waiting time using a simple formula.
    
    FORMULA:
    waiting_time = (patients_in_queue / doctors_available) * appointment_duration * time_multiplier
    
    This is a simplified calculation for educational purposes.
    Real hospitals use more complex scheduling algorithms!
    """
    
    # Step 1: Get the average time for this appointment type
    # If type not found, use 15 minutes as default
    avg_appointment_time = APPOINTMENT_TIMES.get(appointment_type, 15)
    
    # Step 2: Get the time multiplier for this part of the day
    # If time not found, use 1.0 (normal)
    time_multiplier = TIME_MULTIPLIERS.get(time_of_day, 1.0)
    
    # Step 3: Make sure we don't divide by zero!
    # If no doctors available, set to 1 (at least one doctor)
    if doctors_available <= 0:
        doctors_available = 1
    
    # Step 4: Calculate the base waiting time
    # Logic: Each doctor can see patients in parallel
    # So we divide the queue by number of doctors
    patients_per_doctor = patients_in_queue / doctors_available
    
    # Step 5: Multiply by average appointment time
    base_waiting_time = patients_per_doctor * avg_appointment_time
    
    # Step 6: Apply the time-of-day multiplier
    final_waiting_time = base_waiting_time * time_multiplier
    
    # Step 7: Round to nearest whole number
    return round(final_waiting_time)


def get_queue_status(waiting_time):
    """
    Give a friendly status message based on waiting time.
    
    Categories:
    - Very Short: 0-15 minutes
    - Short: 16-30 minutes
    - Moderate: 31-60 minutes
    - Long: 61-90 minutes
    - Very Long: 90+ minutes
    """
    if waiting_time <= 15:
        return {
            "status": "Very Short",
            "message": "Great news! You will be seen very soon.",
            "color": "green"
        }
    elif waiting_time <= 30:
        return {
            "status": "Short",
            "message": "Not too long! Please have a seat.",
            "color": "lightgreen"
        }
    elif waiting_time <= 60:
        return {
            "status": "Moderate",
            "message": "Please be patient. The doctors are working hard.",
            "color": "orange"
        }
    elif waiting_time <= 90:
        return {
            "status": "Long",
            "message": "We apologize for the delay. Thank you for waiting.",
            "color": "orangered"
        }
    else:
        return {
            "status": "Very Long",
            "message": "We are very busy. Consider rescheduling if not urgent.",
            "color": "red"
        }


def get_tips(waiting_time, appointment_type):
    """
    Provide helpful tips while waiting.
    """
    tips = []
    
    # General tips based on waiting time
    if waiting_time > 30:
        tips.append("You can grab a coffee from the cafeteria")
        tips.append("Make sure your phone is charged")
    
    if waiting_time > 60:
        tips.append("Consider bringing something to read")
    
    # Tips based on appointment type
    if appointment_type == "lab_test":
        tips.append("Remember to stay hydrated before your test")
    elif appointment_type == "checkup":
        tips.append("Have your previous medical reports ready")
    elif appointment_type == "specialist":
        tips.append("Write down any questions you want to ask the doctor")
    
    # Default tip if list is empty
    if len(tips) == 0:
        tips.append("Please keep your appointment card ready")
    
    return tips


# ============================================================
# API ENDPOINT - Receives data and returns waiting time
# ============================================================
@app.post("/estimate")
async def estimate_waiting_time(data: AppointmentData):
    """
    Main function to estimate waiting time.
    
    Steps:
    1. Receive appointment data from frontend
    2. Calculate waiting time using our formula
    3. Get queue status message
    4. Generate helpful tips
    5. Return everything as JSON
    """
    
    # Step 1: Calculate the waiting time
    waiting_time = calculate_waiting_time(
        data.patients_in_queue,
        data.doctors_available,
        data.appointment_type,
        data.time_of_day
    )
    
    # Step 2: Get the queue status
    status_info = get_queue_status(waiting_time)
    
    # Step 3: Get tips for the patient
    tips = get_tips(waiting_time, data.appointment_type)
    
    # Step 4: Get current time for the record
    current_time = datetime.now().strftime("%H:%M")
    
    # Step 5: Calculate expected appointment time
    # Add waiting time to current hour (simplified)
    expected_hour = datetime.now().hour + (waiting_time // 60)
    expected_minute = datetime.now().minute + (waiting_time % 60)
    
    # Handle minute overflow
    if expected_minute >= 60:
        expected_hour += 1
        expected_minute -= 60
    
    # Handle hour overflow (past midnight)
    expected_hour = expected_hour % 24
    
    expected_time = f"{expected_hour:02d}:{expected_minute:02d}"
    
    # Step 6: Return the result as JSON
    return {
        "patient_name": data.patient_name,
        "estimated_wait_minutes": waiting_time,
        "queue_status": status_info["status"],
        "status_message": status_info["message"],
        "status_color": status_info["color"],
        "current_time": current_time,
        "expected_appointment_time": expected_time,
        "patients_ahead": data.patients_in_queue,
        "doctors_working": data.doctors_available,
        "tips": tips
    }


# ============================================================
# Run the server (for testing)
# ============================================================
if __name__ == "__main__":
    import uvicorn
    # Start server on port 8002
    print("Starting Waiting Time Estimator on http://localhost:8002")
    uvicorn.run(app, host="0.0.0.0", port=8002)
