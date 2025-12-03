from sqlalchemy import Column, String, Float, DateTime, Boolean
import datetime
from app.database import Base

class Invoice(Base):
    __tablename__ = "invoices"

    invoice_id = Column(String, primary_key=True, index=True)
    provider_name = Column(String)
    invoice_number = Column(String)
    issue_date = Column(DateTime, default=datetime.datetime.utcnow)
    due_date = Column(DateTime, nullable=True)
    total_amount = Column(Float)
    tax_amount = Column(Float)
    currency = Column(String)
    current_state = Column(String, default="RECEIVED")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow)
    extraction_ok = Column(Boolean, default=True)
    extracted_data = Column(String, nullable=True)
