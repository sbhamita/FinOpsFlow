# ==========================================================
# FINOPSFLOW - SQL UNIT ECONOMICS AUTOMATION
# ==========================================================

# Step 1: Import required libraries

import pandas as pd
from pathlib import Path

# Step 2: Import MySQL connection function

from db_connection import create_connection


# Step 3: Define project directories

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = BASE_DIR / "reports" / "unit_economics"

# Create report directory if it does not exist

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# Step 4: Display project information

print("\n==============================================")
print(" FINOPSFLOW - SQL UNIT ECONOMICS AUTOMATION")
print("==============================================")

print("\nReport directory:", REPORT_DIR)
