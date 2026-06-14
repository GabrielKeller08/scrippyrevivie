"""Report generator service for LCR emission - Stage 4"""

from typing import Dict, Optional
from datetime import datetime, timedelta
from uuid import uuid4
from app.models.classification import Classification, LCRReport

class ReportGenerator:
    """
    Report Generator Service
    
    Stage 4: Consolidação Final
    Emite o Laudo de Classificação de Resíduo (LCR)
    """
    
    def __init__(self):
        """Initialize report generator"""
        self.lcr_validity_days = 365  # LCR valid for 1 year
    
    def generate_lcr_report(
        self,
        classification: Classification,
        include_details: bool = True
    ) -> LCRReport:
        """
        Generate formal LCR (Laudo de Classificação de Resíduo)
        
        Args:
            classification: Classification result from stage 3
            include_details: Include detailed analysis in report
            
        Returns:
            LCRReport with formal LCR document
        """
        
        now = datetime.utcnow()
        valid_until = now + timedelta(days=self.lcr_validity_days)
        
        lcr_document = self._build_lcr_document(
            classification,
            include_details
        )
        
        lcr_report = LCRReport(
            id=uuid4(),
            classification_id=classification.id,
            waste_classification=classification,
            lcr_document=lcr_document,
            metadata={
                "generated_by": "ReviveAmbiental v0.1.0",
                "norm_version": "ABNT NBR 10004:2024",
                "validity_days": self.lcr_validity_days
            },
            final_class=classification.hazard_class,
            generated_at=now,
            valid_until=valid_until
        )
        
        return lcr_report
    
    def _build_lcr_document(
        self,
        classification: Classification,
        include_details: bool
    ) -> Dict:
        """Build formal LCR document structure"""
        
        lcr_doc = {
            "document_type": "Laudo de Classificação de Resíduo (LCR)",
            "norm_reference": "ABNT NBR 10004:2024",
            "classification": {
                "final_class": classification.hazard_class,
                "lgr_code": classification.lgr_code,
                "hazard_properties": classification.hazard_properties
            },
            "generated_at": datetime.utcnow().isoformat()
        }
        
        if include_details:
            lcr_doc["detailed_analysis"] = {
                "pre_classification": classification.pre_classification.dict(),
                "has_pops": classification.has_pops,
                "toxicity_score": classification.toxicity_score
            }
        
        return lcr_doc
    
    def export_lcr_to_json(self, lcr_report: LCRReport) -> Dict:
        """Export LCR report to JSON format"""
        return lcr_report.dict()
    
    def export_lcr_to_pdf(self, lcr_report: LCRReport) -> Optional[str]:
        """
        Export LCR report to PDF format
        
        TODO: Implement PDF generation (reportlab, WeasyPrint, etc)
        """
        return None
