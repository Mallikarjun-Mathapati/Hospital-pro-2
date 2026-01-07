# Hospital AI Multi-Dashboard Project

A simple, student-friendly hospital management system with three AI-powered mini projects.

---

## Project Overview

This project contains **3 mini hospital applications**:

| #   | Application            | Description                                    | Port |
| --- | ---------------------- | ---------------------------------------------- | ---- |
| 1   | Patient Risk Checker   | Predicts patient health risk (Low/Medium/High) | 8001 |
| 2   | Waiting Time Estimator | Estimates appointment waiting time             | 8002 |
| 3   | Medicine Stock Tracker | Tracks inventory and expiry dates              | 8003 |

---

## File Structure

```
Hospital project/
|
|-- patient_risk_app.py      # Backend for Patient Risk Checker
|-- waiting_time_app.py      # Backend for Waiting Time Estimator
|-- medicine_stock_app.py    # Backend for Medicine Stock Tracker
|
|-- index.html               # Main dashboard (links to all projects)
|-- patient.html             # Frontend for Patient Risk Checker
|-- waiting.html             # Frontend for Waiting Time Estimator
|-- medicine.html            # Frontend for Medicine Stock Tracker
|
|-- requirements.txt         # Python dependencies
|-- README.md                # This file
```

---

## How to Run the Project

### Step 1: Install Python Dependencies

Open a terminal in the project folder and run:

```bash
pip install -r requirements.txt
```

### Step 2: Start All Three Python Servers

You need to open **3 separate terminal windows** and run each server:

**Terminal 1 - Patient Risk Checker (Port 8001):**

```bash
python patient_risk_app.py
```

**Terminal 2 - Waiting Time Estimator (Port 8002):**

```bash
python waiting_time_app.py
```

**Terminal 3 - Medicine Stock Tracker (Port 8003):**

```bash
python medicine_stock_app.py
```

### Step 3: Open the Dashboard

Open `index.html` in your web browser:

- Double-click the file, OR
- Right-click > Open with > Your browser

---

## How Each Module Works

### 1. Patient Risk Checker

**What it does:**

- Takes patient health data (age, blood pressure, sugar, heart rate, BMI)
- Calculates a risk score using simple rules
- Returns risk level: Low, Medium, or High

**Simple Logic:**

```
Risk Score = Age Points + BP Points + Sugar Points + Heart Rate Points + BMI Points

- Score 0-3  = Low Risk (Green)
- Score 4-6  = Medium Risk (Yellow)
- Score 7+   = High Risk (Red)
```

**Training Data:** Includes 9 sample patients for reference.

---

### 2. Waiting Time Estimator

**What it does:**

- Takes queue information and doctor availability
- Calculates estimated waiting time
- Shows expected appointment time

**Simple Formula:**

```
Waiting Time = (Patients in Queue / Doctors Available) x Appointment Duration x Time Multiplier

Time Multipliers:
- Morning: 1.3 (30% busier)
- Afternoon: 1.0 (normal)
- Evening: 0.8 (20% less busy)
```

**Training Data:** Includes historical queue data for reference.

---

### 3. Medicine Stock Tracker

**What it does:**

- Tracks medicine stock levels
- Predicts when stock will run out
- Highlights near-expiry medicines

**Simple Formulas:**

```
Days Until Stockout = Current Stock / Daily Usage

Reorder Quantity = (Daily Usage x 7) + (Daily Usage x 14)
                 = Lead time stock + Safety buffer
```

**Training Data:** Includes 8 sample medicines with stock and expiry data.

---

## Technology Used

| Component     | Technology              |
| ------------- | ----------------------- |
| Backend       | Python + FastAPI        |
| Frontend      | HTML + CSS + JavaScript |
| Communication | REST API (JSON)         |
| Server        | Uvicorn                 |

---

## Important Notes

- **DISCLAIMER:** This is for EDUCATIONAL purposes only - NOT for real medical use!
- All calculations use simple formulas (not complex machine learning)
- Code is heavily commented for easy understanding
- Designed to look like a classroom project

---

## Troubleshooting

**Problem: "Could not connect to server" error**

- Make sure all 3 Python servers are running
- Check if ports 8001, 8002, 8003 are available

**Problem: "Module not found" error**

- Run `pip install -r requirements.txt`

**Problem: HTML pages not working**

- Open HTML files directly in a browser (not from VS Code preview)
- Make sure you're opening `index.html` first

---

## Created For

Educational purposes - perfect for students learning:

- FastAPI basics
- REST API concepts
- Frontend-Backend communication
- Simple AI/prediction logic

---

**Happy Learning!**
