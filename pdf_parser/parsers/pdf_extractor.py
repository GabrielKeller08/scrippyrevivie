"""
PDF text and table extraction module using pdfplumber.
Handles extraction while preserving section structure and numbering.
"""

import re
from typing import Dict, List, Any, Optional
import pdfplumber


class PDFExtractor:
    """Extracts text and tables from PDF files while preserving structure."""
    
    # Pattern for FDS section headers: "1 - Section Name" or "1 – Section Name"
    SECTION_HEADER_PATTERN = r"^\s*(\d+)\s*[\-–]\s*(.+?)(?:\s*$|\s+\()"
    
    def __init__(self, caminho_pdf: str):
        """
        Initialize PDF extractor.
        
        Args:
            caminho_pdf: Path to PDF file to extract
        """
        self.caminho_pdf = caminho_pdf
        self.pdf = None
        self.texto_completo = ""
        self.paginas_texto = []
        self.secoes = {}
    
    def extrair_pdf(self) -> Dict[str, Any]:
        """
        Extract all text from PDF preserving section structure.
        
        Returns:
            Dictionary with extracted content:
            {
                'texto_completo': str,
                'paginas': List[str],
                'secoes': Dict[int, str],
                'tabelas': List[List[List[str]]]
            }
        """
        try:
            with pdfplumber.open(self.caminho_pdf) as pdf:
                self.pdf = pdf
                
                # Extract text from all pages
                self._extrair_texto_paginas()
                
                # Combine all text
                self.texto_completo = "\n".join(self.paginas_texto)
                
                # Segment into sections
                self._segmentar_secoes()
                
                # Extract tables
                tabelas = self._extrair_tabelas()
                
                return {
                    'texto_completo': self.texto_completo,
                    'paginas': self.paginas_texto,
                    'secoes': self.secoes,
                    'tabelas': tabelas
                }
        except Exception as e:
            raise RuntimeError(f"Erro ao extrair PDF: {str(e)}")
    
    def _extrair_texto_paginas(self) -> None:
        """Extract text from each page of PDF."""
        for pagina in self.pdf.pages:
            texto = pagina.extract_text()
            if texto:
                self.paginas_texto.append(texto)
    
    def _segmentar_secoes(self) -> None:
        """
        Segment extracted text into FDS sections.
        Identifies sections by numbered headers (1 - , 2 - , etc).
        """
        # Split by section headers
        linhas = self.texto_completo.split('\n')
        secao_atual = None
        conteudo_secao = []
        
        for linha in linhas:
            # Try to match section header
            match = re.match(self.SECTION_HEADER_PATTERN, linha, re.IGNORECASE)
            
            if match:
                # Save previous section if exists
                if secao_atual is not None and conteudo_secao:
                    self.secoes[secao_atual] = '\n'.join(conteudo_secao).strip()
                
                # Start new section
                try:
                    secao_atual = int(match.group(1))
                    conteudo_secao = [linha]
                except (ValueError, IndexError):
                    continue
            else:
                # Add line to current section
                if secao_atual is not None:
                    conteudo_secao.append(linha)
        
        # Save last section
        if secao_atual is not None and conteudo_secao:
            self.secoes[secao_atual] = '\n'.join(conteudo_secao).strip()
    
    def _extrair_tabelas(self) -> List[List[List[str]]]:
        """
        Extract all tables from PDF.
        
        Returns:
            List of tables, each table is List of rows, each row is List of cells
        """
        tabelas = []
        
        try:
            for pagina in self.pdf.pages:
                tabelas_pagina = pagina.extract_tables()
                if tabelas_pagina:
                    for tabela in tabelas_pagina:
                        # Convert to string lists
                        tabela_processada = []
                        for linha in tabela:
                            linha_processada = [
                                str(cell).strip() if cell else ""
                                for cell in linha
                            ]
                            tabela_processada.append(linha_processada)
                        tabelas.append(tabela_processada)
        except Exception as e:
            # Tables are optional, log but don't fail
            print(f"Aviso ao extrair tabelas: {str(e)}")
        
        return tabelas
    
    def obter_secao(self, numero_secao: int) -> Optional[str]:
        """
        Get text content of specific section.
        
        Args:
            numero_secao: Section number (1-15)
            
        Returns:
            Section text or None if not found
        """
        return self.secoes.get(numero_secao)
    
    def obter_todas_secoes(self) -> Dict[int, str]:
        """Get all sections."""
        return self.secoes.copy()
    
    def obter_texto_completo(self) -> str:
        """Get full extracted text."""
        return self.texto_completo
