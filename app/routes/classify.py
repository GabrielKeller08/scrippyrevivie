"""Route handlers for /classify endpoint - Stage 1 & 2"""

from fastapi import APIRouter, HTTPException
from typing import List
from uuid import uuid4
from app.models.waste import WasteInput
from app.models.classification import PreClassification, Classification
from app.services.semantic_parser import SemanticParser

router = APIRouter(
    prefix="/classify",
    tags=["classification"]
)

# Initialize services
semantic_parser = SemanticParser()

@router.post("/semantic")
async def classify_semantic(waste_input: WasteInput) -> PreClassification:
    """
    Stage 1 & 2: Semantic classification and LGR framework matching
    
    Entrada:
      - waste_description: descrição textual do resíduo
      - source_code: código de origem
      - raw_materials: matérias-primas
      - lab_results: resultados de laboratório
      - documents: referências a PDFs
    
    Saída:
      - pre_classification com LGR codes candidatos
      - confidence_score
      - uncertainty_flags
    """
    try:
        # Stage 1: Parse waste description semantically
        pre_classification = semantic_parser.parse_waste_description(waste_input)
        
        # TODO: Stage 2: LGR framework matching from lista_brasileira.json
        
        return pre_classification
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/lgr/{lgr_code}")
async def get_lgr_details(lgr_code: str):
    """
    Get details about a specific LGR code from lista_brasileira.json
    
    Example: /classify/lgr/06 04 03
    """
    try:
        # TODO: Load from /data/nbr_tables/lista_brasileira.json
        return {
            "lgr_code": lgr_code,
            "description": "Placeholder description",
            "category": "Placeholder"
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"LGR code not found: {str(e)}")
