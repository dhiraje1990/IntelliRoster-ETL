import os
import pandas as pd
import random
from faker import Faker
from datetime import datetime, timedelta

# Initialize Faker
fake = Faker()

# Create data directory if it doesn't exist
os.makedirs("data", exist_ok=True)

# Roles and skills to randomize
roles = ["Nurse", "Doctor", "Forklift Operator", "Warehouse Manager", "Cashier", "Security"]
notes = [
    "Requires CPR cert", "Night shift", "Forklift Certified", 
    "On-call", "Needs manager approval", None, None
]

def generate_client_a_data(num_rows=1000):
    """
    Client A Schema: emp_no, shift_start_time (DD-MM-YYYY HH:MM), duration_hrs, role, notes
    Messiness: Occasional missing roles, random string in duration.
    """
    data = []
    for _ in range(num_rows):
        start_date = fake.date_time_between(start_date='-30d', end_date='+30d')
        # Messy: Sometimes duration is an integer, sometimes a string, sometimes null
        duration = random.choice([8, 12, "eight hours", None]) 
        
        data.append({
            "emp_no": f"EMP-{random.randint(1000, 9999)}",
            "shift_start_time": start_date.strftime("%d-%m-%Y %H:%M"),
            "duration_hrs": duration,
            "role": random.choice(roles) if random.random() > 0.05 else None, # 5% missing roles
            "notes": random.choice(notes)
        })
    pd.DataFrame(data).to_csv("data/client_a_roster.csv", index=False)
    print(f"Generated {num_rows} rows for Client A -> data/client_a_roster.csv")

def generate_client_b_data(num_rows=1000):
    """
    Client B Schema: EmployeeID, Date (MM/DD/YY), Start, End, JobTitle
    Messiness: Completely different column names and date formats from Client A.
    """
    data = []
    for _ in range(num_rows):
        date = fake.date_between(start_date='-30d', end_date='+30d')
        start_hour = random.randint(6, 18)
        
        data.append({
            "EmployeeID": random.randint(10000, 99999),
            "Date": date.strftime("%m/%d/%y"),
            "Start": f"{start_hour:02d}:00",
            "End": f"{(start_hour + random.choice([4, 8, 10])):02d}:00",
            "JobTitle": random.choice(roles)
        })
    pd.DataFrame(data).to_csv("data/client_b_roster.csv", index=False)
    print(f"Generated {num_rows} rows for Client B -> data/client_b_roster.csv")

if __name__ == "__main__":
    print("Generating mock roster data...")
    # Generating 5,000 rows each to give Spark some data to chew on later
    generate_client_a_data(5000)
    generate_client_b_data(5000)
    print("Data generation complete!")