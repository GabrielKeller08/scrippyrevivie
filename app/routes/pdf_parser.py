"""
FastAPI router for PDF FDS parsing endpoints.
Provides endpoints to upload and parse FDS PDFs.
"""

import tempfile
import os
from pathlib import Path
from typing import Dict, Any

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse

from pdf_parser import FDSParser
from scripts.semantic_search_rag import WasteCodeSearcher

router = APIRouter(prefix="/parse-fds", tags=["PDF Parser"])

# Initialize parsers (lazy loaded)
fds_parser = None
waste_searcher = None


def _get_fds_parser():
    """Lazy load FDS parser instance."""
    global fds_parser
    if fds_parser is None:
        fds_parser = FDSParser()
    return fds_parser


def _get_waste_searcher():
    """Lazy load waste code searcher instance."""
    global waste_searcher
    if waste_searcher is None:
        waste_searcher = WasteCodeSearcher()
    return waste_searcher


@router.post("/parse", summary="Parse FDS PDF")
async def parse_fds(file: UploadFile = File(...)) -> JSONResponse:
    """
    Upload and parse an FDS (Safety Data Sheet) PDF file.
    
    Returns all 14 sections extracted from the PDF as JSON.
    
    Args:
        file: PDF file to parse
        
    Returns:
        JSON with all extracted FDS sections:
        {
            'nome_arquivo': str,
            'data_extracao': str,
            'idioma': str,
            'secao_1_identificacao': {...},
            'secao_2_perigos': {...},
            ... (14 total sections)
        }
        
    Raises:
        HTTPException 400: Invalid file format
        HTTPException 500: PDF processing error
    """
    # Validate file format
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Apenas arquivos PDF são aceitos"
        )
    
    # Create temporary file
    temp_file = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
            content = await file.read()
            tmp.write(content)
            temp_file = tmp.name
        
        # Parse PDF
        parser = _get_fds_parser()
        resultado = parser.processar_pdf(temp_file)
        
        return JSONResponse(
            status_code=200,
            content=resultado
        )
        
    except RuntimeError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao processar PDF: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro inesperado: {str(e)}"
        )
    finally:
        # Clean up temporary file
        if temp_file and os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except Exception:
                pass


@router.post("/parse-with-search", summary="Parse FDS and Classify Waste")
async def parse_fds_with_search(file: UploadFile = File(...)) -> JSONResponse:
    """
    Upload and parse an FDS PDF, then classify extracted waste using semantic search.
    
    Returns FDS data plus waste classification result.
    
    Args:
        file: PDF file to parse
        
    Returns:
        JSON with structure:
        {
            'fds_data': { all 15 FDS sections },
            'waste_classification': {
                'codigo': str,
                'descricao': str,
                'confianca': str,
                'pontuacao': float,
                'notas': str
            }
        }
        
    Raises:
        HTTPException 400: Invalid file format
        HTTPException 500: PDF processing error
    """
    # Validate file format
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Apenas arquivos PDF são aceitos"
        )
    
    # Create temporary file
    temp_file = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
            content = await file.read()
            tmp.write(content)
            temp_file = tmp.name
        
        # Parse PDF
        parser = _get_fds_parser()
        fds_resultado = parser.processar_pdf(temp_file)
        
        # Extract product name for semantic search
        nome_produto = None
        if fds_resultado.get('secao_1_identificacao'):
            nome_produto = fds_resultado['secao_1_identificacao'].get('nome_produto')
        
        # Classify waste if product name found
        classificacao = None
        if nome_produto:
            try:
                searcher = _get_waste_searcher()
                classificacao = searcher.classify_waste(nome_produto)
            except Exception as e:
                # Log but don't fail - return FDS data without classification
                print(f"Aviso: Classificação falhou para '{nome_produto}': {str(e)}")
        
        # Build response
        response = {
            'fds_data': fds_resultado,
            'waste_classification': classificacao if classificacao else None
        }
        
        return JSONResponse(
            status_code=200,
            content=response
        )
        
    except RuntimeError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao processar PDF: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erro inesperado: {str(e)}"
        )
    finally:
        # Clean up temporary file
        if temp_file and os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except Exception:
                pass


@router.get("/health", summary="Parser Health Check")
async def health() -> JSONResponse:
    """
    Check PDF parser service health and readiness.
    
    Returns:
        JSON with status information
    """
    try:
        # Try to initialize parsers to verify they work
        parser = _get_fds_parser()
        searcher = _get_waste_searcher()
        
        return JSONResponse(
            status_code=200,
            content={
                'status': 'healthy',
                'service': 'PDF Parser',
                'version': '1.0.0',
                'endpoints': [
                    'POST /parse-fds/parse - Parse FDS PDF',
                    'POST /parse-fds/parse-with-search - Parse + Classify Waste',
                    'GET /parse-fds/health - Health check'
                ]
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={
                'status': 'unhealthy',
                'error': str(e)
            }
        )
