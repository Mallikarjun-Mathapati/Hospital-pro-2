# ============================================================
# MEDICINE STOCK & EXPIRY TRACKER - FastAPI Backend
# ============================================================
# This app tracks medicine inventory, predicts when stock will run out,
# and highlights medicines that are near their expiry date.
# 
# Simple inventory management for educational purposes!
# ============================================================

# Step 1: Import required libraries
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta

# Step 2: Create the FastAPI app
app = FastAPI()

# Step 3: Allow frontend to connect (CORS settings)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# DATA STRUCTURES
# ============================================================

# Define what medicine data looks like
class MedicineInput(BaseModel):
    medicine_name: str      # Name of the medicine
    current_stock: int      # How many units we have now
    daily_usage: int        # How many units we use per day (average)
    expiry_date: str        # Expiry date in format YYYY-MM-DD


# Define structure for checking single medicine
class SingleMedicineCheck(BaseModel):
    medicine_name: str
    current_stock: int
    daily_usage: int
    expiry_date: str


# ============================================================
# SAMPLE TRAINING DATA / MEDICINE DATABASE
# In a real app, this would come from a database
# ============================================================

SAMPLE_MEDICINES = [
    {
        "name": "Paracetamol 500mg",
        "stock": 150,
        "daily_usage": 10,
        "expiry": "2025-03-15",
        "category": "Pain Relief"
    },
    {
        "name": "Amoxicillin 250mg",
        "stock": 80,
        "daily_usage": 8,
        "expiry": "2025-02-20",
        "category": "Antibiotic"
    },
    {
        "name": "Omeprazole 20mg",
        "stock": 45,
        "daily_usage": 5,
        "expiry": "2025-06-10",
        "category": "Antacid"
    },
    {
        "name": "Metformin 500mg",
        "stock": 200,
        "daily_usage": 15,
        "expiry": "2025-08-25",
        "category": "Diabetes"
    },
    {
        "name": "Cetrizine 10mg",
        "stock": 30,
        "daily_usage": 6,
        "expiry": "2025-01-30",
        "category": "Allergy"
    },
    {
        "name": "Aspirin 75mg",
        "stock": 100,
        "daily_usage": 7,
        "expiry": "2025-04-12",
        "category": "Blood Thinner"
    },
    {
        "name": "Vitamin D3",
        "stock": 60,
        "daily_usage": 4,
        "expiry": "2025-12-01",
        "category": "Supplement"
    },
    {
        "name": "Ibuprofen 400mg",
        "stock": 25,
        "daily_usage": 8,
        "expiry": "2025-02-05",
        "category": "Pain Relief"
    },
]


def calculate_days_until_stockout(current_stock, daily_usage):
    """
    Calculate how many days until medicine runs out.
    
    SIMPLE FORMULA:
    days_remaining = current_stock / daily_usage
    
    Example: 100 tablets with 10/day usage = 10 days
    """
    
    # Prevent division by zero
    if daily_usage <= 0:
        return 999  # If no usage, stock lasts "forever"
    
    # Calculate days remaining
    days_remaining = current_stock / daily_usage
    
    # Round down (we can't have half days)
    return int(days_remaining)


def calculate_days_until_expiry(expiry_date_str):
    """
    Calculate how many days until medicine expires.
    
    Steps:
    1. Convert expiry date string to date object
    2. Get today's date
    3. Subtract to find difference
    """
    
    try:
        # Step 1: Parse the expiry date
        # Format: YYYY-MM-DD (e.g., "2025-06-15")
        expiry_date = datetime.strptime(expiry_date_str, "%Y-%m-%d").date()
        
        # Step 2: Get today's date
        today = datetime.now().date()
        
        # Step 3: Calculate the difference
        difference = expiry_date - today
        
        # Return number of days (can be negative if already expired)
        return difference.days
        
    except ValueError:
        # If date format is wrong, return -1 to indicate error
        return -1


def get_stock_status(days_until_stockout):
    """
    Get stock status based on days remaining.
    
    Categories:
    - Critical: Less than 7 days
    - Low: 7-14 days
    - Moderate: 15-30 days
    - Good: More than 30 days
    """
    
    if days_until_stockout < 7:
        return {
            "status": "Critical",
            "message": "URGENT: Order immediately!",
            "color": "red",
            "priority": 1
        }
    elif days_until_stockout < 14:
        return {
            "status": "Low",
            "message": "Running low. Place order soon.",
            "color": "orange",
            "priority": 2
        }
    elif days_until_stockout < 30:
        return {
            "status": "Moderate",
            "message": "Stock is adequate. Monitor regularly.",
            "color": "yellow",
            "priority": 3
        }
    else:
        return {
            "status": "Good",
            "message": "Sufficient stock available.",
            "color": "green",
            "priority": 4
        }


def get_expiry_status(days_until_expiry):
    """
    Get expiry status based on days until expiration.
    
    Categories:
    - Expired: Already expired (negative days)
    - Critical: Less than 30 days
    - Warning: 30-90 days
    - Safe: More than 90 days
    """
    
    if days_until_expiry < 0:
        return {
            "status": "Expired",
            "message": "REMOVE FROM STOCK! Already expired.",
            "color": "black",
            "priority": 0
        }
    elif days_until_expiry < 30:
        return {
            "status": "Critical",
            "message": "Expiring soon! Use first or return.",
            "color": "red",
            "priority": 1
        }
    elif days_until_expiry < 90:
        return {
            "status": "Warning",
            "message": "Expiring within 3 months. Monitor.",
            "color": "orange",
            "priority": 2
        }
    else:
        return {
            "status": "Safe",
            "message": "Good shelf life remaining.",
            "color": "green",
            "priority": 3
        }


def calculate_reorder_quantity(daily_usage, lead_time_days=7, buffer_days=14):
    """
    Calculate how much medicine to reorder.
    
    SIMPLE FORMULA:
    reorder_qty = (daily_usage * lead_time) + (daily_usage * buffer)
    
    - Lead time: Days it takes for new stock to arrive (default: 7 days)
    - Buffer: Extra days of safety stock (default: 14 days)
    
    Example: 10 units/day, 7 day lead time, 14 day buffer
    = (10 * 7) + (10 * 14) = 70 + 140 = 210 units
    """
    
    lead_time_stock = daily_usage * lead_time_days
    buffer_stock = daily_usage * buffer_days
    
    total_reorder = lead_time_stock + buffer_stock
    
    return total_reorder


# ============================================================
# API ENDPOINTS
# ============================================================

@app.post("/check-medicine")
async def check_single_medicine(medicine: SingleMedicineCheck):
    """
    Check a single medicine's stock and expiry status.
    
    Steps:
    1. Calculate days until stockout
    2. Calculate days until expiry
    3. Get status for both
    4. Calculate reorder quantity
    5. Return comprehensive report
    """
    
    # Step 1: Calculate stockout days
    days_stockout = calculate_days_until_stockout(
        medicine.current_stock,
        medicine.daily_usage
    )
    
    # Step 2: Calculate expiry days
    days_expiry = calculate_days_until_expiry(medicine.expiry_date)
    
    # Step 3: Get status information
    stock_status = get_stock_status(days_stockout)
    expiry_status = get_expiry_status(days_expiry)
    
    # Step 4: Calculate reorder quantity if needed
    reorder_qty = 0
    if days_stockout < 14:
        reorder_qty = calculate_reorder_quantity(medicine.daily_usage)
    
    # Step 5: Determine if this medicine needs attention
    needs_attention = (
        stock_status["priority"] <= 2 or  # Low or Critical stock
        expiry_status["priority"] <= 1    # Critical or Expired
    )
    
    # Step 6: Calculate the estimated stockout date
    stockout_date = (datetime.now() + timedelta(days=days_stockout)).strftime("%Y-%m-%d")
    
    # Step 7: Return the result
    return {
        "medicine_name": medicine.medicine_name,
        "current_stock": medicine.current_stock,
        "daily_usage": medicine.daily_usage,
        "days_until_stockout": days_stockout,
        "estimated_stockout_date": stockout_date,
        "stock_status": stock_status["status"],
        "stock_message": stock_status["message"],
        "stock_color": stock_status["color"],
        "expiry_date": medicine.expiry_date,
        "days_until_expiry": days_expiry,
        "expiry_status": expiry_status["status"],
        "expiry_message": expiry_status["message"],
        "expiry_color": expiry_status["color"],
        "suggested_reorder_quantity": reorder_qty,
        "needs_attention": needs_attention
    }


@app.get("/sample-inventory")
async def get_sample_inventory():
    """
    Get the sample medicine inventory with calculated statuses.
    This is useful for demonstration/testing.
    """
    
    inventory_report = []
    
    # Process each medicine in our sample data
    for med in SAMPLE_MEDICINES:
        
        # Calculate days until stockout
        days_stockout = calculate_days_until_stockout(
            med["stock"],
            med["daily_usage"]
        )
        
        # Calculate days until expiry
        days_expiry = calculate_days_until_expiry(med["expiry"])
        
        # Get statuses
        stock_status = get_stock_status(days_stockout)
        expiry_status = get_expiry_status(days_expiry)
        
        # Calculate stockout date
        stockout_date = (datetime.now() + timedelta(days=days_stockout)).strftime("%Y-%m-%d")
        
        # Add to report
        inventory_report.append({
            "medicine_name": med["name"],
            "category": med["category"],
            "current_stock": med["stock"],
            "daily_usage": med["daily_usage"],
            "days_until_stockout": days_stockout,
            "stockout_date": stockout_date,
            "stock_status": stock_status["status"],
            "stock_color": stock_status["color"],
            "expiry_date": med["expiry"],
            "days_until_expiry": days_expiry,
            "expiry_status": expiry_status["status"],
            "expiry_color": expiry_status["color"]
        })
    
    # Sort by priority (most urgent first)
    # Lower stockout days = more urgent
    inventory_report.sort(key=lambda x: x["days_until_stockout"])
    
    return {
        "inventory_count": len(inventory_report),
        "report_date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "medicines": inventory_report
    }


# ============================================================
# Run the server (for testing)
# ============================================================
if __name__ == "__main__":
    import uvicorn
    # Start server on port 8003
    print("Starting Medicine Stock Tracker on http://localhost:8003")
    uvicorn.run(app, host="0.0.0.0", port=8003)
