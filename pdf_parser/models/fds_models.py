"""
Pydantic v2 models for FDS (Ficha com Dados de Segurança) data structures.
Maps to NBR 14725:2023 Brazilian Safety Data Sheet standard.

Each model represents one section of the FDS with optional fields
for flexible PDF template handling.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class IdentificacaoModelo(BaseModel):
    """Section 1: Product Identification / Identificação do Produto"""
    model_config = ConfigDict(from_attributes=True)
    
    nome_produto: Optional[str] = Field(None, description="Product name (required for semantic search)")
    codigo_produto: Optional[str] = Field(None, description="Product code or reference")
    fabricante: Optional[str] = Field(None, description="Manufacturer name")
    endereco_fabricante: Optional[str] = Field(None, description="Manufacturer address")
    telefone_contato: Optional[str] = Field(None, description="Contact phone number")
    email_contato: Optional[str] = Field(None, description="Contact email")
    uso_recomendado: Optional[str] = Field(None, description="Recommended use/application")
    restricoes_uso: Optional[str] = Field(None, description="Use restrictions")


class PerigosModelo(BaseModel):
    """Section 2: Hazard Identification / Identificação de Perigos"""
    model_config = ConfigDict(from_attributes=True)
    
    classificacao_perigos: Optional[List[str]] = Field(None, description="Hazard classifications (GHS)")
    categorias_perigos: Optional[List[str]] = Field(None, description="Hazard categories")
    elementos_pictogramas: Optional[List[str]] = Field(None, description="Pictogram elements")
    palavras_aviso: Optional[List[str]] = Field(None, description="Signal words (Perigo/Atenção)")
    indicacoes_perigo: Optional[List[str]] = Field(None, description="Hazard statements (H-codes)")
    perigos_adicionais: Optional[str] = Field(None, description="Additional hazards not classified")


class ComposicaoModelo(BaseModel):
    """Section 3: Composition/Information on Ingredients / Composição"""
    model_config = ConfigDict(from_attributes=True)
    
    ingredientes: Optional[List[Dict[str, Any]]] = Field(None, description="List of ingredients with concentration")
    nome_quimico: Optional[str] = Field(None, description="Chemical name")
    numero_cas: Optional[str] = Field(None, description="CAS Registry Number")
    concentracao_percentual: Optional[float] = Field(None, description="Concentration percentage")
    impurezas_aditivos: Optional[str] = Field(None, description="Impurities and additives information")
    substancia_pura: Optional[bool] = Field(None, description="Whether substance is pure")


class PrimeirosSocorrosModelo(BaseModel):
    """Section 4: First-Aid Measures / Medidas de Primeiros Socorros"""
    model_config = ConfigDict(from_attributes=True)
    
    inalacao: Optional[str] = Field(None, description="Inhalation first aid measures")
    contato_pele: Optional[str] = Field(None, description="Skin contact first aid measures")
    contato_olhos: Optional[str] = Field(None, description="Eye contact first aid measures")
    ingestao: Optional[str] = Field(None, description="Ingestion first aid measures")
    sintomas_efeitos: Optional[str] = Field(None, description="Symptoms and effects")
    notas_medicas: Optional[str] = Field(None, description="Medical notes and advice")


class CombateIncendioModelo(BaseModel):
    """Section 5: Fire-Fighting Measures / Medidas de Combate ao Incêndio"""
    model_config = ConfigDict(from_attributes=True)
    
    meios_extincao: Optional[List[str]] = Field(None, description="Suitable extinguishing media")
    meios_nao_adequados: Optional[List[str]] = Field(None, description="Unsuitable extinguishing media")
    perigos_fogo: Optional[str] = Field(None, description="Fire hazards")
    produtos_combustao: Optional[List[str]] = Field(None, description="Combustion products")
    equipamentos_protecao: Optional[str] = Field(None, description="Personal protective equipment for firefighters")


class DerramamentoModelo(BaseModel):
    """Section 6: Accidental Release Measures / Medidas para Derramamento"""
    model_config = ConfigDict(from_attributes=True)
    
    precaucoes_pessoais: Optional[str] = Field(None, description="Personal precautions")
    medidas_ambientais: Optional[str] = Field(None, description="Environmental precautions")
    metodos_limpeza: Optional[str] = Field(None, description="Cleanup methods")
    equipamentos_necessarios: Optional[List[str]] = Field(None, description="Required equipment")
    nao_permitir: Optional[List[str]] = Field(None, description="Do not allow items")


class ManuseioArmazenamentoModelo(BaseModel):
    """Section 7: Handling and Storage / Manuseio e Armazenamento"""
    model_config = ConfigDict(from_attributes=True)
    
    medidas_prevencao: Optional[str] = Field(None, description="Preventive measures/handling advice")
    condicoes_armazenamento: Optional[str] = Field(None, description="Storage conditions (temperature, humidity, etc.)")
    temperatura_min: Optional[float] = Field(None, description="Minimum storage temperature (°C)")
    temperatura_max: Optional[float] = Field(None, description="Maximum storage temperature (°C)")
    luz_ventilacao: Optional[str] = Field(None, description="Light and ventilation requirements")
    incompatibilidades: Optional[List[str]] = Field(None, description="Incompatible materials")
    tamanho_embalagem: Optional[List[str]] = Field(None, description="Available package sizes")


class ExposicaoProtecaoModelo(BaseModel):
    """Section 8: Exposure Controls and Personal Protection / Controles de Exposição e Proteção Pessoal"""
    model_config = ConfigDict(from_attributes=True)
    
    limites_exposicao: Optional[Dict[str, Any]] = Field(None, description="Occupational exposure limits")
    controles_engenharia: Optional[List[str]] = Field(None, description="Engineering controls")
    epi_olhos: Optional[str] = Field(None, description="Eye protection (PPE)")
    epi_maos: Optional[str] = Field(None, description="Hand protection (PPE)")
    epi_corpo: Optional[str] = Field(None, description="Body protection (PPE)")
    epi_respiratorio: Optional[str] = Field(None, description="Respiratory protection (PPE)")
    higiene_trabalho: Optional[str] = Field(None, description="Work hygiene measures")


class PropriedadesModelo(BaseModel):
    """Section 9: Physical and Chemical Properties / Propriedades Físicas e Químicas"""
    model_config = ConfigDict(from_attributes=True)
    
    aparencia: Optional[str] = Field(None, description="Physical form and appearance")
    odor: Optional[str] = Field(None, description="Odor characteristics")
    ph: Optional[float] = Field(None, description="pH value")
    ponto_fusao: Optional[str] = Field(None, description="Melting point")
    ponto_ebulicao: Optional[str] = Field(None, description="Boiling point")
    densidade: Optional[float] = Field(None, description="Density (g/cm³ or kg/L)")
    viscosidade: Optional[str] = Field(None, description="Viscosity")
    solubilidade: Optional[Dict[str, Any]] = Field(None, description="Solubility in various solvents")
    pressao_vapor: Optional[str] = Field(None, description="Vapor pressure")
    ponto_fulgor: Optional[str] = Field(None, description="Flash point")


class EstabilidadeModelo(BaseModel):
    """Section 10: Stability and Reactivity / Estabilidade e Reatividade"""
    model_config = ConfigDict(from_attributes=True)
    
    estabilidade_quimica: Optional[str] = Field(None, description="Chemical stability")
    condicoes_evitar: Optional[List[str]] = Field(None, description="Conditions to avoid")
    materiais_evitar: Optional[List[str]] = Field(None, description="Incompatible materials")
    produtos_perigosos: Optional[List[str]] = Field(None, description="Hazardous decomposition products")
    reacoes_perigosas: Optional[str] = Field(None, description="Possibility of hazardous reactions")
    polimerizacao: Optional[str] = Field(None, description="Polymerization risk")


class ToxicologiaModelo(BaseModel):
    """Section 11: Toxicological Information / Informações Toxicológicas"""
    model_config = ConfigDict(from_attributes=True)
    
    tox_aguda_oral: Optional[str] = Field(None, description="Acute oral toxicity (LD50)")
    tox_aguda_dermica: Optional[str] = Field(None, description="Acute dermal toxicity (LD50)")
    tox_aguda_inalacao: Optional[str] = Field(None, description="Acute inhalation toxicity (LC50)")
    irritacao_pele: Optional[str] = Field(None, description="Skin irritation")
    irritacao_olhos: Optional[str] = Field(None, description="Eye irritation")
    sensibilizacao_respiratoria: Optional[str] = Field(None, description="Respiratory sensitization")
    sensibilizacao_pele: Optional[str] = Field(None, description="Skin sensitization")
    mutagenicidade: Optional[str] = Field(None, description="Mutagenic effects")
    carcinogenicidade: Optional[str] = Field(None, description="Carcinogenic effects")
    toxicidade_reprodutiva: Optional[str] = Field(None, description="Reproductive toxicity")
    toxicidade_alvo_orgaos: Optional[str] = Field(None, description="Target organ toxicity")


class EcologiaModelo(BaseModel):
    """Section 12: Ecological Information / Informações Ecológicas"""
    model_config = ConfigDict(from_attributes=True)
    
    toxicidade_aquatica: Optional[Dict[str, Any]] = Field(None, description="Aquatic toxicity data")
    persistencia_degradacao: Optional[str] = Field(None, description="Persistence and degradability")
    mobilidade_solo: Optional[str] = Field(None, description="Mobility in soil")
    bioconcentracao: Optional[str] = Field(None, description="Bioconcentration factor")
    perigo_ambiental: Optional[str] = Field(None, description="Environmental hazard assessment")


class DestinacaoModelo(BaseModel):
    """Section 13: Disposal Considerations / Considerações Sobre Destinação"""
    model_config = ConfigDict(from_attributes=True)
    
    metodos_disposicao: Optional[List[str]] = Field(None, description="Waste disposal methods")
    codigo_residuo: Optional[str] = Field(None, description="Waste code classification (e.g., NBR 10004)")
    precaucoes_disposicao: Optional[str] = Field(None, description="Precautions for waste disposal")
    nao_descarregar: Optional[str] = Field(None, description="Do not discharge restrictions")
    recuperacao_reciclagem: Optional[str] = Field(None, description="Recovery/recycling possibilities")


class TransporteModelo(BaseModel):
    """Section 14: Transport Information / Informações de Transporte"""
    model_config = ConfigDict(from_attributes=True)
    
    classificacao_transporte: Optional[str] = Field(None, description="Transport classification")
    numero_onu: Optional[str] = Field(None, description="UN number")
    nome_embarque: Optional[str] = Field(None, description="Proper shipping name")
    classe_risco: Optional[str] = Field(None, description="Hazard class for transport")
    grupo_embalagem: Optional[str] = Field(None, description="Packing group")
    perigos_transporte: Optional[str] = Field(None, description="Transport hazards")
    precaucoes_transporte: Optional[List[str]] = Field(None, description="Transport precautions")


class OutrasInformacoesModelo(BaseModel):
    """Section 15: Regulatory and other information / Outras Informações Regulatórias"""
    model_config = ConfigDict(from_attributes=True)
    
    data_preparacao: Optional[str] = Field(None, description="Date of FDS preparation")
    data_revisao: Optional[str] = Field(None, description="Date of last revision")
    versao: Optional[str] = Field(None, description="FDS version number")
    normas_referencias: Optional[List[str]] = Field(None, description="Referenced standards (NBR 14725, GHS, etc.)")
    preparado_por: Optional[str] = Field(None, description="Prepared by (name/department)")
    informacoes_adicionais: Optional[str] = Field(None, description="Additional information")


class FDSCompleta(BaseModel):
    """
    Complete FDS (Safety Data Sheet) document model.
    Aggregates all 14 sections + metadata.
    """
    model_config = ConfigDict(from_attributes=True)
    
    # Metadata
    nome_arquivo: Optional[str] = Field(None, description="Original PDF filename")
    data_extracao: Optional[str] = Field(None, description="Extraction timestamp (ISO format)")
    idioma: str = Field(default="pt-BR", description="Language code")
    
    # All 14 FDS sections
    secao_1_identificacao: Optional[IdentificacaoModelo] = Field(None, description="Section 1: Product Identification")
    secao_2_perigos: Optional[PerigosModelo] = Field(None, description="Section 2: Hazard Identification")
    secao_3_composicao: Optional[ComposicaoModelo] = Field(None, description="Section 3: Composition")
    secao_4_primeiros_socorros: Optional[PrimeirosSocorrosModelo] = Field(None, description="Section 4: First-Aid Measures")
    secao_5_combate_incendio: Optional[CombateIncendioModelo] = Field(None, description="Section 5: Fire-Fighting Measures")
    secao_6_derramamento: Optional[DerramamentoModelo] = Field(None, description="Section 6: Accidental Release Measures")
    secao_7_manuseio_armazenamento: Optional[ManuseioArmazenamentoModelo] = Field(None, description="Section 7: Handling and Storage")
    secao_8_exposicao_protecao: Optional[ExposicaoProtecaoModelo] = Field(None, description="Section 8: Exposure Controls and PPE")
    secao_9_propriedades: Optional[PropriedadesModelo] = Field(None, description="Section 9: Physical and Chemical Properties")
    secao_10_estabilidade: Optional[EstabilidadeModelo] = Field(None, description="Section 10: Stability and Reactivity")
    secao_11_toxicologia: Optional[ToxicologiaModelo] = Field(None, description="Section 11: Toxicological Information")
    secao_12_ecologia: Optional[EcologiaModelo] = Field(None, description="Section 12: Ecological Information")
    secao_13_destinacao: Optional[DestinacaoModelo] = Field(None, description="Section 13: Disposal Considerations")
    secao_14_transporte: Optional[TransporteModelo] = Field(None, description="Section 14: Transport Information")
    secao_15_outras_informacoes: Optional[OutrasInformacoesModelo] = Field(None, description="Section 15: Other Information")
    
    def model_dump_json(self, **kwargs) -> str:
        """Override to ensure clean JSON output with Pydantic v2"""
        return super().model_dump_json(exclude_none=True, **kwargs)
