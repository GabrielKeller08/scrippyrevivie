"""Motor de Cálculo de Toxicidade - Stage 3
Conforme ABNT NBR 10004-2:2024
"""

import logging
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Optional, Union
import json
from pathlib import Path
from pydantic import BaseModel, Field, field_validator, ConfigDict

logger = logging.getLogger(__name__)

# Constantes
HAZARD_CLASS_I = "Classe I - Perigoso"
HAZARD_CLASS_II = "Classe II - Não Perigoso"
PH_ACIDIC_LIMIT = 2.0
PH_BASIC_LIMIT = 12.5
FATOR_M_THRESHOLD = Decimal("1.0")
PRECISION = 6


class ChemicalComponent(BaseModel):
    """Componente químico individual."""
    name: str = Field(..., min_length=1)
    cas_number: str = Field(..., min_length=5)
    concentration: Union[Decimal, float]
    unit: str = Field(default="mg/L", pattern="^(mg/L|mg/kg)$")
    
    @field_validator('concentration', mode='before')
    @classmethod
    def validate_concentration(cls, v):
        decimal_value = Decimal(str(v))
        if decimal_value <= 0:
            raise ValueError("Concentração deve ser positiva")
        return decimal_value.quantize(Decimal(10) ** -PRECISION, rounding=ROUND_HALF_UP)


class ComplianceFlag(BaseModel):
    """Flag de conformidade."""
    component: str
    flag_type: str
    value: str
    limit: str
    message: str


class ToxicityInput(BaseModel):
    """Entrada para cálculo de toxicidade."""
    components: List[ChemicalComponent]
    pH: Union[Decimal, float] = Field(..., ge=0.0, le=14.0)
    has_pops: bool = Field(default=False)
    lgr_code: str = Field(..., min_length=8)
    
    @field_validator('pH', mode='before')
    @classmethod
    def validate_pH(cls, v):
        return Decimal(str(v))


class ToxicityResult(BaseModel):
    """Resultado do cálculo de toxicidade."""
    hazard_class: str
    hazard_properties: List[str] = []
    toxicity_factor_m: Optional[Decimal] = None
    compliance_flags: List[ComplianceFlag] = []
    explanation: str
    
    model_config = ConfigDict(json_encoders={Decimal: str})


class ToxicityCalculator:
    """Motor de cálculo de toxicidade conforme ABNT NBR 10004-2:2024."""
    
    def __init__(self):
        self.toxicity_limits: Dict[str, Dict] = {}
        self.pops_list: Dict[str, Dict] = {}
        self._load_data()
        logger.info(f"ToxicityCalculator: {len(self.toxicity_limits)} substâncias carregadas")
    
    def _load_data(self):
        """Carrega dados dos JSONs."""
        limits_path = Path(__file__).parent.parent.parent / "data" / "nbr_tables" / "toxicity_limits.json"
        pops_path = Path(__file__).parent.parent.parent / "data" / "nbr_tables" / "pops_list.json"
        
        # Carregar limites
        if limits_path.exists():
            with open(limits_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for item in data.get('substance_limits', []):
                    self.toxicity_limits[item['cas_number']] = item
        
        # Carregar POPs
        if pops_path.exists():
            with open(pops_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for item in data.get('pops', []):
                    self.pops_list[item['cas_number']] = item
    
    def calculate_toxicity(self, input_data: ToxicityInput) -> ToxicityResult:
        """Calcula classificação de toxicidade."""
        hazard_class = HAZARD_CLASS_II
        hazard_properties = []
        compliance_flags = []
        factor_m = None
        
        # 1. Verificar POPs
        if input_data.has_pops:
            hazard_class = HAZARD_CLASS_I
            hazard_properties.append("Poluentes Orgânicos Persistentes (POPs)")
        
        # 2. Calcular Fator M
        factor_m = self._calculate_factor_m(input_data.components)
        
        if not input_data.has_pops and factor_m is not None and factor_m >= FATOR_M_THRESHOLD:
            hazard_class = HAZARD_CLASS_I
            hazard_properties.append("Toxicidade Crônica - Fator M ≥ 1.0")
            
            for component in input_data.components:
                if component.cas_number in self.toxicity_limits:
                    limit = Decimal(str(self.toxicity_limits[component.cas_number]['hazard_class_i_limit']))
                    compliance_flags.append(ComplianceFlag(
                        component=component.name,
                        flag_type="FATOR_M_CONTRIBUICAO",
                        value=str(component.concentration),
                        limit=str(limit),
                        message=f"{component.name}: {component.concentration} mg/L / {limit} mg/L"
                    ))
        
        # 3. Verificar pH
        if not input_data.has_pops and hazard_class != HAZARD_CLASS_I and self._check_corrosivity(input_data.pH):
            hazard_class = HAZARD_CLASS_I
            if input_data.pH <= Decimal(str(PH_ACIDIC_LIMIT)):
                hazard_properties.append(f"Corrosividade Ácida (pH ≤ {PH_ACIDIC_LIMIT})")
            else:
                hazard_properties.append(f"Corrosividade Básica (pH ≥ {PH_BASIC_LIMIT})")
        
        # Explicação
        explanation = self._generate_explanation(input_data, hazard_class, factor_m)
        
        logger.info(f"[calculate] LGR: {input_data.lgr_code}, Classe: {hazard_class}")
        
        return ToxicityResult(
            hazard_class=hazard_class,
            hazard_properties=hazard_properties,
            toxicity_factor_m=factor_m,
            compliance_flags=compliance_flags,
            explanation=explanation
        )
    
    def _calculate_factor_m(self, components: List[ChemicalComponent]) -> Optional[Decimal]:
        """Calcula Fator M = Σ(Ci/Li)."""
        factor_m = Decimal(0)
        found = 0
        
        for component in components:
            if component.cas_number in self.toxicity_limits:
                limit = Decimal(str(self.toxicity_limits[component.cas_number]['hazard_class_i_limit']))
                if limit > 0:
                    factor_m += component.concentration / limit
                    found += 1
        
        if found == 0:
            return None
        
        return factor_m.quantize(Decimal(10) ** -PRECISION, rounding=ROUND_HALF_UP)
    
    def _check_corrosivity(self, pH: Decimal) -> bool:
        """Verifica corrosividade por pH."""
        return pH <= Decimal(str(PH_ACIDIC_LIMIT)) or pH >= Decimal(str(PH_BASIC_LIMIT))
    
    def _generate_explanation(self, input_data: ToxicityInput, hazard_class: str, factor_m: Optional[Decimal]) -> str:
        """Gera explicação textual."""
        explanation = f"Resíduo LGR {input_data.lgr_code} classificado como {hazard_class} conforme ABNT NBR 10004-2:2024."
        
        if input_data.has_pops:
            explanation += "\nPresença de POPs detectada."
        elif factor_m and factor_m >= FATOR_M_THRESHOLD:
            explanation += f"\nFator M = {factor_m} ≥ 1.0"
        elif self._check_corrosivity(input_data.pH):
            explanation += f"\npH = {input_data.pH} (corrosivo)"
        else:
            explanation += "\nResíduo em conformidade com limites normáticos."
        
        return explanation
