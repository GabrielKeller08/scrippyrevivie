"""Waste data models for ReviveAmbiental API"""

from typing import List, Dict, Optional
from pydantic import BaseModel
from datetime import datetime
from uuid import UUID

class WasteInput(BaseModel):
    """Input model for waste classification"""
    waste_description: str
    origin_process: str
    raw_materials: List[str]
    lab_results: Dict[str, float]
    documents: Optional[List[str]] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "waste_description": "Resíduo oleoso de processo metalúrgico",
                "origin_process": "Laminação de aço",
                "raw_materials": ["óleo mineral", "ferro"],
                "lab_results": {"pb": 150, "cd": 5, "pH": 3.2},
                "documents": ["doc_001.pdf"]
            }
        }

class Document(BaseModel):
    """Document reference model"""
    id: str
    filename: str
    content_type: str
    uploaded_at: datetime

class WasteMetadata(BaseModel):
    """Metadata for waste classification"""
    client_id: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    responsible: Optional[str] = None
    notes: Optional[str] = None
