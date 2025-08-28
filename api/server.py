# ===========================================
# File: api/server.py
# Purpose: REST API endpoints for simulation + prediction
# ===========================================
from fastapi import FastAPI


app = FastAPI()


@app.post("/simulate")
def run_simulation(input_payload: dict):
"""
Run SPV cost simulation given input parameters.
Return simulation results as JSON.
"""
pass


@app.post("/predict")
def run_prediction(restaurant_payload: dict):
"""
Run MAPAQ risk prediction given restaurant details.
Return probability scores + risk category.
"""
pass
