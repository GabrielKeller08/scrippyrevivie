"""
Rotas FastAPI para Busca Semântica de Códigos NBR
Integração do motor RAG com a API
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import logging

from scripts.semantic_search_rag import WasteCodeSearcher

logger = logging.getLogger(__name__)

# Inicializar searcher (singleton)
_searcher = None

def get_searcher() -> WasteCodeSearcher:
    """Obtém instância singleton do searcher."""
    global _searcher
    if _searcher is None:
        logger.info("Inicializando WasteCodeSearcher...")
        _searcher = WasteCodeSearcher()
    return _searcher


# ============================================================================
# MODELOS PYDANTIC
# ============================================================================

class WasteDescriptionInput(BaseModel):
    """Input para busca de código NBR."""
    description: str = Field(..., min_length=10, description="Descrição do resíduo")
    
    class Config:
        json_schema_extra = {
            "example": {
                "description": "Lodo de tratamento de efluentes contendo cromo"
            }
        }


class AlternativeCodeResult(BaseModel):
    """Código alternativo sugerido."""
    code: str
    description: str
    score: float


class SuccessResult(BaseModel):
    """Resultado bem-sucedido de busca."""
    status: str = "sucesso"
    code: str = Field(..., description="Código NBR encontrado")
    description: str = Field(..., description="Descrição oficial NBR")
    origin: str = Field(..., description="Origem/processo")
    category: str = Field(..., description="Categoria (Perigoso/Não Perigoso)")
    confidence: str = Field(..., description="Nível de confiança")
    similarity_score: float = Field(..., description="Score de similaridade 0-1")
    justification: str = Field(..., description="Explicação da escolha")
    pops_concern: bool = Field(..., description="Possível presença de POPs")
    alternative_codes: List[AlternativeCodeResult] = Field(default_factory=list)


class LowConfidenceResult(BaseModel):
    """Resultado com baixa confiança."""
    status: str = "baixa_confiança"
    recommendation: str = "Solicitar Análise Laboratorial"
    reason: str
    candidates: List[AlternativeCodeResult] = Field(default_factory=list)


class NotFoundResult(BaseModel):
    """Resultado quando nenhum código é encontrado."""
    status: str = "não_encontrado"
    recommendation: str = "Solicitar Análise Laboratorial"
    reason: str


WasteCodeSearchResult = Dict[str, Any]  # Aceitaqualquer resposta com status variável


# ============================================================================
# ROTAS
# ============================================================================

router = APIRouter(prefix="/search", tags=["Busca Semântica"])


@router.post(
    "/waste-code",
    summary="Buscar código NBR por descrição",
    description="Utiliza busca semântica para encontrar o código NBR mais apropriado"
)
async def search_waste_code(input_data: WasteDescriptionInput) -> Dict[str, Any]:
    """
    Busca o código NBR mais próximo para uma descrição de resíduo.
    
    Utiliza:
    - Busca semântica com LangChain
    - Fallback para similaridade textual
    - Proteção contra alucinações (não inventa códigos)
    
    **Exemplo:**
    ```json
    {
        "description": "Lodo de tratamento de efluentes contendo cromo"
    }
    ```
    
    **Resposta (sucesso):**
    ```json
    {
        "status": "sucesso",
        "code": "10 01 01",
        "description": "Cinzas de combustão de carvão",
        "confidence": "alta",
        ...
    }
    ```
    
    **Resposta (não encontrado):**
    ```json
    {
        "status": "não_encontrado",
        "recommendation": "Solicitar Análise Laboratorial",
        "reason": "Nenhum código NBR se encaixa com precisão"
    }
    ```
    """
    try:
        searcher = get_searcher()
        result = searcher.classify_waste(input_data.description)
        
        logger.info(f"Busca realizada: {input_data.description}")
        logger.info(f"Resultado: {result.get('status', 'desconhecido')}")
        
        return result
    
    except Exception as e:
        logger.error(f"Erro na busca: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao processar busca: {str(e)}"
        )


@router.get(
    "/examples",
    summary="Obter exemplos de descrições",
    description="Retorna exemplos de descrições que podem ser buscadas"
)
async def get_examples():
    """Retorna exemplos de descrições para teste."""
    examples = [
        "Lodo de tratamento de efluentes contendo cromo",
        "Cinzas de combustão de carvão",
        "Resíduos oleosos de processo metalúrgico",
        "Borracha descartada de pneumáticos",
        "Solo contaminado com chumbo de obra civil",
        "Resíduos de dessulfuração de petróleo",
        "Vidro quebrado de laboratório",
        "Papel contaminado com óleo",
    ]
    
    return {
        "examples": examples,
        "total": len(examples),
        "description": "Exemplos de descrições de resíduos para busca semântica"
    }


@router.get(
    "/stats",
    summary="Estatísticas da base de dados",
    description="Informações sobre quantos códigos NBR estão disponíveis"
)
async def get_stats():
    """Retorna estatísticas sobre a base de dados."""
    try:
        searcher = get_searcher()
        
        # Contar categorias
        categories = {}
        for code in searcher.waste_codes:
            cat = code.category
            categories[cat] = categories.get(cat, 0) + 1
        
        pops_count = sum(1 for code in searcher.waste_codes if code.pops_concern)
        
        return {
            "total_codes": len(searcher.waste_codes),
            "categories": categories,
            "pops_concern_count": pops_count,
            "status": "pronto"
        }
    
    except Exception as e:
        logger.error(f"Erro ao obter estatísticas: {e}")
        raise HTTPException(
            status_code=500,
            detail="Erro ao obter estatísticas"
        )


@router.get(
    "/health",
    summary="Verificar saúde do serviço",
    description="Verifica se o motor de busca está operacional"
)
async def health_check():
    """Verifica saúde do serviço."""
    try:
        searcher = get_searcher()
        is_ready = len(searcher.waste_codes) > 0
        
        return {
            "status": "pronto" if is_ready else "não_pronto",
            "waste_codes_loaded": len(searcher.waste_codes),
            "vector_store_available": searcher.vector_store is not None
        }
    
    except Exception as e:
        return {
            "status": "erro",
            "error": str(e)
        }
