from fastapi import FastAPI, Query
import pandas as pd
from typing import Optional
from services.filters import apply_filters
from fastapi.middleware.cors import CORSMiddleware

from services.insights_genration import generate_insights

app = FastAPI(
    title="Aadhaar Societal Intelligence API",
    description="Backend APIs for analytics dashboard",
    version="1.0"
)

# 🔐 CORS CONFIGURATION
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",   # React dev
        "http://127.0.0.1:5173", # React dev
    ],
    allow_credentials=True, 
    allow_methods=["*"],          # GET, POST, etc.
    allow_headers=["*"],          # Authorization, Content-Type
)

# Load processed data ONCE (fast)
df = pd.read_csv("data/unified_aadhaar_insights.csv")
df["month"] = pd.to_datetime(df["month"])

# GET /kpis

@app.get("/kpis")
def get_kpis(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    state: Optional[str] = None,
    district: Optional[str] = None
):
    filtered = apply_filters(df, start_date, end_date, state, district)

    return {
        "total_enrollment": int(filtered["total_enrollment"].sum()),
        "total_demo_updates": int(filtered["total_demo_updates"].sum()),
        "total_bio_updates": int(filtered["total_bio_updates"].sum()),
        "update_to_enroll_ratio": round(
            filtered["update_to_enroll_ratio"].mean(), 2
        ),
        "anomaly_regions": int(filtered["bio_anomaly"].sum())
    }


# GET /trends
@app.get("/trends")
def get_trends(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    state: Optional[str] = None,
    district: Optional[str] = None
):
    filtered = apply_filters(df, start_date, end_date, state, district)

    monthly = (
        filtered
        .groupby("month")[[
            "total_enrollment",
            "total_demo_updates",
            "total_bio_updates"
        ]]
        .sum()
        .reset_index()
    )

    return monthly.to_dict(orient="records")


# GET /states/burden
@app.get("/states/burden")
def state_burden(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    filtered = apply_filters(df, start_date, end_date)

    state_df = (
        filtered
        .groupby("state")[[
            "total_demo_updates",
            "total_bio_updates"
        ]]
        .sum()
        .reset_index()
    )

    state_df["burden"] = (
        state_df["total_demo_updates"] +
        state_df["total_bio_updates"]
    )

    return (
        state_df
        .sort_values("burden", ascending=False)
        .head(10)
        .to_dict(orient="records")
    )


# GET /life-stage
@app.get("/life-stage")
def life_stage(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    state: Optional[str] = None
):
    filtered = apply_filters(df, start_date, end_date, state)

    return {
        "children_updates": int(filtered["total_bio_updates"].sum()),
        "adult_updates": int(filtered["total_demo_updates"].sum())
    }

#GET /anomalies
@app.get("/anomalies")
def anomalies(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    state: Optional[str] = None
):
    filtered = apply_filters(df, start_date, end_date, state)

    anomalies_df = filtered[filtered["bio_anomaly"] == True]

    return (
        anomalies_df[[
            "state",
            "district",
            "total_bio_updates"
        ]]
        .sort_values("total_bio_updates", ascending=False)
        .head(20)
        .to_dict(orient="records")
    )


# GET /filters/states
@app.get("/filters/states")
def get_states():
    return sorted(df["state"].unique().tolist())

# GET /filters/districts?state=Uttar%20Pradesh
@app.get("/filters/districts")
def get_districts(state: str):
    return sorted(
        df[df["state"] == state]["district"].unique().tolist()
    )


@app.get("/insights")
def get_dynamic_insights(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    state: Optional[str] = None,
    district: Optional[str] = None
):
    filtered = apply_filters(df, start_date, end_date, state, district)
    return generate_insights(filtered)
