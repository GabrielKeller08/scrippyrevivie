"""
Rotas para Cálculo de Toxicidade - Stage 3
Conforme ABNT NBR 10004-2:2024

Endpoints:
  POST /calculate/toxicity - Calcula classificação de resíduo
  GET /calculate/toxicity-limits/{cas_number} - Obtém limite de uma substância
  GET /calculate/pops-list - Lista de Poluentes Orgânicos Persistentes
"""

import logging
from fastapi import APIRouter, HTTPException
from typing import List, Optional, Dict
from app.services.toxicity_calculator import (
    ToxicityCalculator,
    ToxicityInput,
    ToxicityResult,
    ChemicalComponent,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/calculate",
    tags=["Toxicity Calculation - Stage 3"]
)

# Initialize motor de cálculo (carrega JSONs automaticamente)
try:
    toxicity_calculator = ToxicityCalculator()
    logger.info("[calculate.py] ToxicityCalculator inicializado com sucesso")
except Exception as e:
    logger.error(f"[calculate.py] Erro ao inicializar ToxicityCalculator: {e}")
    toxicity_calculator = None


@router.post(
    "/toxicity",
    response_model=ToxicityResult,
    summary="Calcular Classificação de Toxicidade",
    description="Realiza cálculo do Fator M e classifica resíduo como Classe I ou II conforme ABNT NBR 10004-2:2024"
)
async def calculate_toxicity_endpoint(input_data: ToxicityInput) -> ToxicityResult:
    """
    ### Stage 3: Avaliação de Toxicidade e Propriedades Perigosas
    
    Calcula o Fator M (Σ Ci/Li) e classifica resíduo conforme NBR 10004-2:2024.
    
    **Prioridade de Classificação:**
    1. Contém POPs → **CLASSE I (Perigoso)**
    2. Fator M ≥ 1.0 → **CLASSE I (Perigoso)**
    3. pH ≤ 2.0 ou pH ≥ 12.5 → **CLASSE I (Perigoso)**
    4. Caso contrário → **CLASSE II (Não Perigoso)**
    
    **Request Body:**
    ```json
    {
      "components": [
        {
          "name": "Chumbo",
          "cas_number": "7439-92-1",
          "concentration": 2.5,
          "unit": "mg/L"
        },
        {
          "name": "Cádmio",
          "cas_number": "7440-43-9",
          "concentration": 0.8,
          "unit": "mg/L"
        }
      ],
      "pH": 6.5,
      "has_pops": false,
      "lgr_code": "06 04 03"
    }
    ```
    
    **Response:**
    ```json
    {
      "hazard_class": "Classe I - Perigoso",
      "hazard_properties": [
        "Toxicidade Crônica - Fator M ≥ 1.0"
      ],
      "toxicity_factor_m": "3.100000",
      "compliance_flags": [
        {
          "property_name": "Fator M (Toxicidade Crônica)",
          "threshold": "1.000000",
          "measured_value": "3.100000",
          "compliant": false,
          "notes": "Σ(Ci/Li) = 3.100000"
        }
      ],
      "explanation": "Fator M = 3.10 ≥ 1.0 (múltiplas substâncias tóxicas) → CLASSE I"
    }
    ```
    
    **Referências Normativas:**
    - ABNT NBR 10004-2:2024 Tabela B.2 (Limites de Concentração)
    - Convenção de Estocolmo (POPs)
    - GHS - Globally Harmonized System
    """
    if toxicity_calculator is None:
        raise HTTPException(
            status_code=500,
            detail="Motor de cálculo não disponível. Verifique arquivos JSON em data/nbr_tables/"
        )
    
    try:
        logger.info(f"[POST /toxicity] LGR: {input_data.lgr_code}, Componentes: {len(input_data.components)}")
        
        # Calcular toxicidade
        result = toxicity_calculator.calculate_toxicity(input_data)
        
        logger.info(f"[POST /toxicity] Resultado: {result.hazard_class}")
        return result
    
    except ValueError as e:
        logger.error(f"[POST /toxicity] Erro de validação: {e}")
        raise HTTPException(status_code=422, detail=f"Erro de validação: {str(e)}")
    except FileNotFoundError as e:
        logger.error(f"[POST /toxicity] Arquivo não encontrado: {e}")
        raise HTTPException(status_code=500, detail=f"Dados não encontrados: {str(e)}")
    except Exception as e:
        logger.error(f"[POST /toxicity] Erro inesperado: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao calcular toxicidade: {str(e)}")


@router.get(
    "/toxicity-limits/{cas_number}",
    summary="Obter Limite de Concentração",
    description="Retorna limites Classe I e II para uma substância específica"
)
async def get_toxicity_limits(cas_number: str) -> Dict:
    """
    ### Consultar Limites de Concentração
    
    Retorna os limites de concentração (Classe I e II) para uma substância específica
    conforme Tabela B.2 da ABNT NBR 10004-2:2024.
    
    **Exemplo de resposta para Chumbo (7439-92-1):**
    ```json
    {
      "cas_number": "7439-92-1",
      "substance": "Chumbo",
      "hazard_class_i_limit": 1.0,
      "hazard_class_ii_limit": 5.0,
      "unit": "mg/L",
      "notes": "Tóxico para reprodução (H61)",
      "status": "encontrado"
    }
    ```
    """
    if toxicity_calculator is None:
        raise HTTPException(status_code=500, detail="Motor de cálculo não disponível")
    
    try:
        limits = toxicity_calculator.get_substance_limit(cas_number)
        
        if limits is None:
            logger.warning(f"[GET /limits] CAS não encontrado: {cas_number}")
            raise HTTPException(
                status_code=404,
                detail=f"CAS number '{cas_number}' não encontrado na tabela de limites"
            )
        
        return {
            "cas_number": cas_number,
            "substance": limits['substance'],
            "hazard_class_i_limit": float(limits['hazard_class_i_limit']),
            "hazard_class_ii_limit": float(limits['hazard_class_ii_limit']),
            "unit": limits['unit'],
            "notes": limits['notes'],
            "status": "encontrado"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[GET /limits] Erro: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao consultar limites: {str(e)}")


@router.get(
    "/pops-list",
    summary="Listar Poluentes Orgânicos Persistentes",
    description="Retorna lista de POPs conforme Convenção de Estocolmo"
)
async def get_pops_list() -> Dict:
    """
    ### Listar POPs
    
    Retorna a lista completa de Poluentes Orgânicos Persistentes (POPs)
    conforme Convenção de Estocolmo, integrada na NBR 10004-2:2024.
    
    **Exemplo de resposta:**
    ```json
    {
      "total": 5,
      "pops": [
        {
          "id": "PCB",
          "name": "Bifenilos Policlorados",
          "cas_number": "1336-36-3",
          "hazard_level": "Extremely High"
        },
        {
          "id": "DDT",
          "name": "DDT",
          "cas_number": "50-29-3",
          "hazard_level": "Extremely High"
        }
      ],
      "status": "carregado"
    }
    ```
    
    **Nota:** Presença de qualquer POP automaticamente classifica resíduo como CLASSE I
    """
    if toxicity_calculator is None:
        raise HTTPException(status_code=500, detail="Motor de cálculo não disponível")
    
    try:
        pops_list = toxicity_calculator.pops_list
        
        pops_data = []
        for cas, pop_info in pops_list.items():
            pops_data.append({
                "cas_number": cas,
                "name": pop_info.get('name', 'Unknown'),
                "hazard_level": pop_info.get('hazard_level', 'Unknown'),
            })
        
        logger.info(f"[GET /pops-list] Retornando {len(pops_data)} POPs")
        
        return {
            "total": len(pops_data),
            "pops": pops_data,
            "status": "carregado"
        }
    
    except Exception as e:
        logger.error(f"[GET /pops-list] Erro: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao consultar POPs: {str(e)}")


@router.get(
    "/substances",
    summary="Listar Todas as Substâncias Conhecidas",
    description="Retorna lista completa de substâncias com limites cadastrados"
)
async def get_all_substances() -> Dict:
    """
    ### Listar Todas as Substâncias
    
    Retorna lista de todas as substâncias químicas com limites de concentração
    disponíveis na base de dados (Tabela B.2 da NBR 10004-2:2024).
    
    **Exemplo de resposta:**
    ```json
    {
      "total": 10,
      "substances": [
        {
          "cas_number": "7439-92-1",
          "name": "Chumbo",
          "unit": "mg/L"
        }
      ],
      "status": "completo"
    }
    ```
    """
    if toxicity_calculator is None:
        raise HTTPException(status_code=500, detail="Motor de cálculo não disponível")
    
    try:
        substances = []
        for cas, limits in toxicity_calculator.toxicity_limits.items():
            substances.append({
                "cas_number": cas,
                "name": limits['substance'],
                "unit": limits['unit']
            })
        
        logger.info(f"[GET /substances] Retornando {len(substances)} substâncias")
        
        return {
            "total": len(substances),
            "substances": substances,
            "status": "completo"
        }
    
    except Exception as e:
        logger.error(f"[GET /substances] Erro: {e}")
        raise HTTPException(status_code=500, detail=f"Erro ao listar substâncias: {str(e)}")
