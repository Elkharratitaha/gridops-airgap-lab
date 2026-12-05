import os
from fastapi import FastAPI

app = FastAPI(title="GridOS Microservice PoC")

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
ENV_NAME = os.getenv("ENV_NAME", "local")


@app.get("/health")
def health():
    return {"status": "UP", "version": APP_VERSION, "env": ENV_NAME}


@app.get("/api/grid/status")
def grid_status():
    return {
        "grid_node": "Massy-Substation-01",
        "frequency_hz": 50.01,
        "load_mw": 420.5,
        "status": "NOMINAL",
        "version": APP_VERSION,
    }