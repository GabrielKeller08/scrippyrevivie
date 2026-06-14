"""Classification data models for ReviveAmbiental API"""

from typing import List, Dict, Optional
from pydantic import BaseModel
from datetime import datetime, timedelta
from uuid import UUID

class PreClassification(BaseModel):
    """Pre-classification result from semantic parser"""
    lgr_codes: List[str]
    confidence_score: float
    uncertainty_flags: List[str] = []
    raw_features: Dict = {}

class Classification(BaseModel):
    """Intermediate classification result"""
    id: UUID
    pre_classification: PreClassification
    lgr_code: str
    has_pops: bool
    hazard_properties: List[str]
    toxicity_score: Optional[float] = None
    hazard_class: str  # "I" ou "II"

class ComplianceFlag(BaseModel):
    """Compliance check result"""
    property_name: str
    threshold: float
    measured_value: float
    compliant: bool
    notes: Optional[str] = None

class ToxicityResult(BaseModel):
    """Toxicity evaluation result"""
    hazard_class: str
    hazard_properties: List[str]
    toxicity_factor_m: Optional[float] = None
    compliance_flags: List[ComplianceFlag]

class LCRReport(BaseModel):
    """Laudo de Classificação de Resíduo (LCR)"""
    id: UUID
    classification_id: UUID
    waste_classification: Classification
    lcr_document: Dict
    metadata: Dict
    final_class: str
    generated_at: datetime
    valid_until: datetime
    pdf_url: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "final_class": "I",
                "generated_at": "2026-05-16T10:00:00Z",
                "valid_until": "2027-05-16T10:00:00Z"
            }
        }
