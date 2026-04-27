from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.sql import func
from database import Base

class RawData(Base):
    """Stores the raw timeseries data fetched from various ETL pipelines."""
    __tablename__ = "raw_data"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, index=True) # e.g., 'FRED', 'FMP'
    series_id = Column(String, index=True) # e.g., 'DGS10', 'SAHMREALTIME'
    date = Column(DateTime, index=True)
    value = Column(Float)
    metadata_json = Column(JSON, nullable=True) # Any extra data
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AggregatedMetric(Base):
    """Stores the calculated metrics for the dashboard (Levels 1 and 2)."""
    __tablename__ = "aggregated_metrics"

    id = Column(Integer, primary_key=True, index=True)
    metric_name = Column(String, index=True) # e.g., 'level_1_overall', 'm_cm'
    date = Column(DateTime, index=True)
    value = Column(Float)
    components_json = Column(JSON, nullable=True) # Weights and inputs used
    created_at = Column(DateTime(timezone=True), server_default=func.now())
