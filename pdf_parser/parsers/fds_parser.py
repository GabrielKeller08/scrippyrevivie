"""
Main FDS Parser orchestrator.
Combines PDF extraction with field detection to produce structured output.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, Union
import json

from pdf_parser.parsers.pdf_extractor import PDFExtractor
from pdf_parser.parsers.field_detector import FieldDetector
from pdf_parser.models.fds_models import (
    FDSCompleta, IdentificacaoModelo, PerigosModelo, ComposicaoModelo,
    PrimeirosSocorrosModelo, CombateIncendioModelo, DerramamentoModelo,
    ManuseioArmazenamentoModelo, ExposicaoProtecaoModelo, PropriedadesModelo,
    EstabilidadeModelo, ToxicologiaModelo, EcologiaModelo,
    DestinacaoModelo, TransporteModelo, OutrasInformacoesModelo
)


class FDSParser:
    """Main orchestrator for FDS PDF parsing and field extraction."""
    
    def __init__(self):
        """Initialize FDS Parser."""
        self.extractor = None
        self.detector = None
        self.campos_extraidos = {}
    
    def processar_pdf(self, caminho_pdf: str) -> Dict[str, Any]:
        """
        Process PDF file and extract all FDS data.
        
        Args:
            caminho_pdf: Path to FDS PDF file
            
        Returns:
            Dictionary with all 15 sections parsed as JSON
            {
                'nome_arquivo': str,
                'data_extracao': str,
                'idioma': str,
                'secao_1_identificacao': dict,
                'secao_2_perigos': dict,
                ... (14 total sections)
            }
        
        Raises:
            RuntimeError: If PDF processing fails
        """
        try:
            # Step 1: Extract text and tables
            self.extractor = PDFExtractor(caminho_pdf)
            resultado_extracao = self.extractor.extrair_pdf()
            
            # Step 2: Detect fields
            self.detector = FieldDetector(resultado_extracao['secoes'])
            self.campos_extraidos = self.detector.detectar_campos()
            
            # Step 3: Build structured output
            fds_json = self._construir_json_saida(caminho_pdf)
            
            return fds_json
            
        except Exception as e:
            raise RuntimeError(f"Erro ao processar PDF {caminho_pdf}: {str(e)}")
    
    def processar_pdf_com_modelo(self, caminho_pdf: str) -> FDSCompleta:
        """
        Process PDF and return structured Pydantic model.
        
        Args:
            caminho_pdf: Path to FDS PDF file
            
        Returns:
            FDSCompleta model instance with all sections
        """
        json_output = self.processar_pdf(caminho_pdf)
        
        # Build Pydantic models for each section
        fds = FDSCompleta(
            nome_arquivo=Path(caminho_pdf).name,
            data_extracao=datetime.now().isoformat(),
            idioma='pt-BR',
            
            secao_1_identificacao=IdentificacaoModelo(**self.campos_extraidos.get(1, {})),
            secao_2_perigos=PerigosModelo(**self.campos_extraidos.get(2, {})),
            secao_3_composicao=ComposicaoModelo(**self.campos_extraidos.get(3, {})),
            secao_4_primeiros_socorros=PrimeirosSocorrosModelo(**self.campos_extraidos.get(4, {})),
            secao_5_combate_incendio=CombateIncendioModelo(**self.campos_extraidos.get(5, {})),
            secao_6_derramamento=DerramamentoModelo(**self.campos_extraidos.get(6, {})),
            secao_7_manuseio_armazenamento=ManuseioArmazenamentoModelo(**self.campos_extraidos.get(7, {})),
            secao_8_exposicao_protecao=ExposicaoProtecaoModelo(**self.campos_extraidos.get(8, {})),
            secao_9_propriedades=PropriedadesModelo(**self.campos_extraidos.get(9, {})),
            secao_10_estabilidade=EstabilidadeModelo(**self.campos_extraidos.get(10, {})),
            secao_11_toxicologia=ToxicologiaModelo(**self.campos_extraidos.get(11, {})),
            secao_12_ecologia=EcologiaModelo(**self.campos_extraidos.get(12, {})),
            secao_13_destinacao=DestinacaoModelo(**self.campos_extraidos.get(13, {})),
            secao_14_transporte=TransporteModelo(**self.campos_extraidos.get(14, {})),
            secao_15_outras_informacoes=OutrasInformacoesModelo(**self.campos_extraidos.get(15, {})),
        )
        
        return fds
    
    def _construir_json_saida(self, caminho_pdf: str) -> Dict[str, Any]:
        """
        Build clean JSON output from extracted fields.
        
        Args:
            caminho_pdf: Original PDF file path
            
        Returns:
            JSON-compatible dictionary with all sections
        """
        output = {
            'nome_arquivo': Path(caminho_pdf).name,
            'data_extracao': datetime.now().isoformat(),
            'idioma': 'pt-BR',
            'secao_1_identificacao': self._limpar_dict(self.campos_extraidos.get(1, {})),
            'secao_2_perigos': self._limpar_dict(self.campos_extraidos.get(2, {})),
            'secao_3_composicao': self._limpar_dict(self.campos_extraidos.get(3, {})),
            'secao_4_primeiros_socorros': self._limpar_dict(self.campos_extraidos.get(4, {})),
            'secao_5_combate_incendio': self._limpar_dict(self.campos_extraidos.get(5, {})),
            'secao_6_derramamento': self._limpar_dict(self.campos_extraidos.get(6, {})),
            'secao_7_manuseio_armazenamento': self._limpar_dict(self.campos_extraidos.get(7, {})),
            'secao_8_exposicao_protecao': self._limpar_dict(self.campos_extraidos.get(8, {})),
            'secao_9_propriedades': self._limpar_dict(self.campos_extraidos.get(9, {})),
            'secao_10_estabilidade': self._limpar_dict(self.campos_extraidos.get(10, {})),
            'secao_11_toxicologia': self._limpar_dict(self.campos_extraidos.get(11, {})),
            'secao_12_ecologia': self._limpar_dict(self.campos_extraidos.get(12, {})),
            'secao_13_destinacao': self._limpar_dict(self.campos_extraidos.get(13, {})),
            'secao_14_transporte': self._limpar_dict(self.campos_extraidos.get(14, {})),
            'secao_15_outras_informacoes': self._limpar_dict(self.campos_extraidos.get(15, {})),
        }
        
        return output
    
    @staticmethod
    def _limpar_dict(d: Dict[str, Any]) -> Dict[str, Any]:
        """
        Remove None and empty values from dictionary for clean JSON.
        
        Args:
            d: Dictionary to clean
            
        Returns:
            Cleaned dictionary
        """
        if not isinstance(d, dict):
            return d
        
        return {
            k: v for k, v in d.items()
            if v is not None
            and v != ""
            and v != []
            and v != {}
            and v is not False
        }
    
    def obter_texto_completo(self) -> Optional[str]:
        """Get full extracted text from last processed PDF."""
        if self.extractor:
            return self.extractor.obter_texto_completo()
        return None
    
    def obter_secao_texto(self, numero: int) -> Optional[str]:
        """Get raw text of specific section from last processed PDF."""
        if self.extractor:
            return self.extractor.obter_secao(numero)
        return None
