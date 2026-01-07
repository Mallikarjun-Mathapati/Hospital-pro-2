# ============================================================
# MAIN.PY - Run All 3 Hospital APIs at Once
# ============================================================
# This file starts all three servers together so you don't 
# need to open 3 separate terminals!
#
# Just run: python main.py
# ============================================================

import threading
import uvicorn

# Step 1: Import all three FastAPI apps
from patient_risk_app import app as patient_app
from waiting_time_app import app as waiting_app
from medicine_stock_app import app as medicine_app


def run_patient_server():
    """Run the Patient Risk Checker on port 8001"""
    print("Starting Patient Risk Checker on http://localhost:8001")
    uvicorn.run(patient_app, host="0.0.0.0", port=8001, log_level="info")


def run_waiting_server():
    """Run the Waiting Time Estimator on port 8002"""
    print("Starting Waiting Time Estimator on http://localhost:8002")
    uvicorn.run(waiting_app, host="0.0.0.0", port=8002, log_level="info")


def run_medicine_server():
    """Run the Medicine Stock Tracker on port 8003"""
    print("Starting Medicine Stock Tracker on http://localhost:8003")
    uvicorn.run(medicine_app, host="0.0.0.0", port=8003, log_level="info")


# ============================================================
# MAIN - Start all servers using threads
# ============================================================
if __name__ == "__main__":
    
    print("=" * 50)
    print("  HOSPITAL AI DASHBOARD - Starting All Servers")
    print("=" * 50)
    print()
    
    # Create threads for each server
    # Threads let us run multiple things at the same time
    thread1 = threading.Thread(target=run_patient_server)
    thread2 = threading.Thread(target=run_waiting_server)
    thread3 = threading.Thread(target=run_medicine_server)
    
    # Start all threads
    thread1.start()
    thread2.start()
    thread3.start()
    
    print()
    print("All servers are running!")
    print()
    print("Open these URLs in your browser:")
    print("  - Patient Risk:    http://localhost:8001")
    print("  - Waiting Time:    http://localhost:8002")
    print("  - Medicine Stock:  http://localhost:8003")
    print()
    print("Or open index.html to use the dashboard!")
    print()
    print("Press Ctrl+C to stop all servers")
    print("=" * 50)
    
    # Wait for all threads to finish (they won't unless you stop them)
    thread1.join()
    thread2.join()
    thread3.join()
