from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import desc
import models, database
from clients import fred

# Create tables if they don't exist
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Antigravity Economic Indicator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Antigravity API running."}

@app.get("/health")
def health_check(db: Session = Depends(database.get_db)):
    # Simple db ping
    return {"status": "healthy"}

@app.post("/etl/fred")
def run_fred_etl(db: Session = Depends(database.get_db)):
    """Fetch the latest DGS10 (10-Year Yield) and store it."""
    try:
        data = fred.fetch_series_latest("DGS10")
        
        # Check if we already have this exact date and series
        existing = db.query(models.RawData).filter(
            models.RawData.series_id == data["series_id"],
            models.RawData.date == data["date"]
        ).first()

        if not existing:
            raw_entry = models.RawData(
                source=data["source"],
                series_id=data["series_id"],
                date=data["date"],
                value=data["value"]
            )
            db.add(raw_entry)
            db.commit()
            return {"status": "success", "message": f"Inserted new data for {data['series_id']} on {data['date']}"}
        else:
            existing.value = data["value"]
            db.commit()
            return {"status": "success", "message": f"Updated existing data for {data['series_id']} on {data['date']}"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/aggregate")
def run_aggregation(db: Session = Depends(database.get_db)):
    """Calculate the M_cm and Level 1 scores."""
    # 1. Fetch latest DGS10
    latest_dgs10 = db.query(models.RawData).filter(
        models.RawData.series_id == "DGS10"
    ).order_by(desc(models.RawData.date)).first()

    if not latest_dgs10:
        raise HTTPException(status_code=400, detail="No DGS10 data found. Run ETL first.")

    dgs10_val = latest_dgs10.value
    
    # 2. Normalize DGS10 (For Phase 1, we use a simple heuristic: 4.5% is high risk. Let's map 0-5% to 0-100 scale).
    # Cap it at 100
    dgs10_score = min(100.0, max(0.0, (dgs10_val / 5.0) * 100))

    # Calculate M_cm (Currently 100% weight on DGS10 until ERP is added)
    m_cm_score = dgs10_score
    
    # Calculate Level 1 Overall (Currently 100% weight on M_cm until M_er is added)
    overall_score = m_cm_score

    # Save M_cm
    m_cm_entry = models.AggregatedMetric(
        metric_name="m_cm",
        date=latest_dgs10.date,
        value=m_cm_score,
        components_json={"DGS10_weight": 1.0, "DGS10_value": dgs10_val}
    )
    db.add(m_cm_entry)

    # Save Overall
    overall_entry = models.AggregatedMetric(
        metric_name="level_1_overall",
        date=latest_dgs10.date,
        value=overall_score,
        components_json={"m_cm_weight": 1.0, "m_er_weight": 0.0}
    )
    db.add(overall_entry)
    
    db.commit()
    return {"status": "success", "m_cm": m_cm_score, "overall": overall_score}

@app.get("/metrics/latest")
def get_latest_metrics(db: Session = Depends(database.get_db)):
    """Fetch the latest aggregated metrics for the dashboard."""
    m_cm = db.query(models.AggregatedMetric).filter(models.AggregatedMetric.metric_name == "m_cm").order_by(desc(models.AggregatedMetric.date)).first()
    overall = db.query(models.AggregatedMetric).filter(models.AggregatedMetric.metric_name == "level_1_overall").order_by(desc(models.AggregatedMetric.date)).first()
    
    latest_dgs10 = db.query(models.RawData).filter(models.RawData.series_id == "DGS10").order_by(desc(models.RawData.date)).first()

    return {
        "level_1_overall": overall.value if overall else 0,
        "m_cm": m_cm.value if m_cm else 0,
        "m_er": 0, # Placeholder until Phase 3
        "level_3": {
            "dgs10": latest_dgs10.value if latest_dgs10 else 0
        }
    }
