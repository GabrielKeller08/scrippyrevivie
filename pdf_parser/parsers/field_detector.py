"""
Semantic field detection module for FDS sections.
Detects specific fields using keyword matching and regex patterns.
Handles template variations from different suppliers.
"""

import re
from typing import Dict, List, Any, Optional
from pdf_parser.models.fds_models import (
    IdentificacaoModelo, PerigosModelo, ComposicaoModelo,
    PrimeirosSocorrosModelo, CombateIncendioModelo, DerramamentoModelo,
    ManuseioArmazenamentoModelo, ExposicaoProtecaoModelo, PropriedadesModelo,
    EstabilidadeModelo, ToxicologiaModelo, EcologiaModelo,
    DestinacaoModelo, TransporteModelo, OutrasInformacoesModelo
)


class FieldDetector:
    """Detects and extracts specific fields from FDS sections."""
    
    # Keywords for field detection (Portuguese + English variations)
    KEYWORDS = {
        # Section 1: Identification
        'nome_produto': ['nome do produto', 'product name', 'denominação', 'designação'],
        'codigo_produto': ['código', 'code', 'número', 'product code', 'referência', 'ref'],
        'fabricante': ['fabricante', 'manufacturer', 'produtor', 'empresa'],
        'telefone': ['telefone', 'phone', 'tele', 'contato'],
        'email': ['e-mail', 'email', 'correio eletrônico'],
        'endereco': ['endereço', 'address', 'local'],
        
        # Section 2: Hazards
        'classificacao': ['classificação', 'hazard classification', 'classe'],
        'pictograma': ['pictograma', 'pictogram', 'símbolo'],
        'palavra_aviso': ['palavra de aviso', 'signal word', 'perigo', 'atenção', 'warning', 'danger'],
        'indicacoes': ['indicações de perigo', 'hazard statements', 'h-code', 'h-statements'],
        
        # Section 3: Composition
        'ingrediente': ['ingrediente', 'ingredient', 'componente', 'substance', 'substância'],
        'concentracao': ['concentração', 'concentration', '%', 'porcentagem'],
        'cas': ['cas number', 'número cas', 'cas n.', 'cas'],
        
        # Section 4: First Aid
        'inalacao': ['inalação', 'inhalation'],
        'contato_pele': ['pele', 'skin contact', 'contato dérmico'],
        'contato_olhos': ['olhos', 'eye contact', 'contato ocular'],
        'ingestao': ['ingestão', 'ingestion', 'ingerido'],
        
        # Section 5: Fire Fighting
        'meios_extincao': ['meio de extinção', 'extinguishing media', 'extintor'],
        'produtos_combustao': ['produtos de combustão', 'combustion products'],
        
        # Section 6: Spill
        'precaucoes': ['precaução', 'precaution', 'cuidado'],
        'limpeza': ['limpeza', 'cleanup', 'coleta'],
        
        # Section 7: Handling and Storage
        'temperatura': ['temperatura', 'temperature', '°c', '°c'],
        'ventilacao': ['ventilação', 'ventilation', 'luz'],
        'incompatibilidade': ['incompatível', 'incompatible', 'incompatibilidade'],
        
        # Section 8: Exposure
        'limite_exposicao': ['limite', 'limit', 'exposure', 'exposição'],
        'epi': ['epi', 'ppe', 'proteção pessoal', 'personal protective'],
        
        # Section 9: Properties
        'aspecto': ['aspecto', 'appearance', 'forma', 'estado físico'],
        'odor': ['odor', 'smell', 'cheiro'],
        'ph': ['ph', 'ph value'],
        'densidade': ['densidade', 'density', 'massa específica'],
        'viscosidade': ['viscosidade', 'viscosity'],
        'ponto_fulgor': ['ponto de fulgor', 'flash point', 'ponto de inflamabilidade'],
        
        # Section 10: Stability
        'estabilidade': ['estabilidade', 'stability', 'estável'],
        'reatividade': ['reatividade', 'reactivity', 'reativo'],
        'decomposicao': ['decomposição', 'decomposition', 'hazardous decomposition'],
        
        # Section 11: Toxicology
        'toxicidade': ['toxicidade', 'toxicity', 'tóxico'],
        'irritacao': ['irritação', 'irritant', 'irritation'],
        'sensibilizacao': ['sensibilização', 'sensitization'],
        'carcinogenicidade': ['carcinogênico', 'carcinogenic'],
        'mutagenicidade': ['mutagênico', 'mutagenic'],
        
        # Section 12: Ecology
        'ecologia': ['ecologia', 'ecology', 'ambiental', 'environmental'],
        'aquatica': ['aquático', 'aquatic', 'água'],
        
        # Section 13: Disposal
        'disposicao': ['disposição', 'disposal', 'destino', 'destinação'],
        'residuo': ['resíduo', 'waste', 'lixo'],
        'codigo_residuo': ['código', 'code', 'classificação de resíduo'],
        
        # Section 14: Transport
        'transporte': ['transporte', 'transport', 'shipping'],
        'numero_onu': ['un number', 'número onu', 'onu'],
        'classe_risco': ['classe', 'hazard class'],
    }
    
    def __init__(self, secoes_texto: Dict[int, str]):
        """
        Initialize field detector.
        
        Args:
            secoes_texto: Dictionary of section number -> text content
        """
        self.secoes = secoes_texto
    
    def detectar_campos(self) -> Dict[int, Dict[str, Any]]:
        """
        Detect and extract fields from all sections.
        
        Returns:
            Dictionary: {section_num: {field_name: field_value}}
        """
        campos_por_secao = {}
        
        # Extract fields for each section
        campos_por_secao[1] = self._extrair_secao_1()
        campos_por_secao[2] = self._extrair_secao_2()
        campos_por_secao[3] = self._extrair_secao_3()
        campos_por_secao[4] = self._extrair_secao_4()
        campos_por_secao[5] = self._extrair_secao_5()
        campos_por_secao[6] = self._extrair_secao_6()
        campos_por_secao[7] = self._extrair_secao_7()
        campos_por_secao[8] = self._extrair_secao_8()
        campos_por_secao[9] = self._extrair_secao_9()
        campos_por_secao[10] = self._extrair_secao_10()
        campos_por_secao[11] = self._extrair_secao_11()
        campos_por_secao[12] = self._extrair_secao_12()
        campos_por_secao[13] = self._extrair_secao_13()
        campos_por_secao[14] = self._extrair_secao_14()
        campos_por_secao[15] = self._extrair_secao_15()
        
        return campos_por_secao
    
    def _obter_texto_secao(self, numero: int) -> str:
        """Safely get text from section."""
        return self.secoes.get(numero, "").lower()
    
    def _buscar_campo(self, texto: str, campo_key: str, extrair_valor: bool = True) -> Optional[str]:
        """
        Search for field value using keywords.
        
        Args:
            texto: Text to search in
            campo_key: Key in KEYWORDS dict
            extrair_valor: Whether to extract value after keyword
            
        Returns:
            Found value or None
        """
        if campo_key not in self.KEYWORDS:
            return None
        
        keywords = self.KEYWORDS[campo_key]
        
        for keyword in keywords:
            pattern = f"{re.escape(keyword)}[:\\s]*([^\\n]*?)(?=\\n|$)"
            match = re.search(pattern, texto, re.IGNORECASE)
            if match:
                valor = match.group(1).strip()
                if valor and extrair_valor:
                    return valor
                elif valor:
                    return "Sim" if valor.lower() not in ['', 'não', 'no'] else "Não"
        
        return None
    
    def _buscar_subsecao(self, texto: str, titulo: str) -> Optional[str]:
        """Extract content of subsection by title."""
        if not texto:
            return None
            
        # Find subsection start - try multiple patterns
        patterns = [
            f"(?:^|\\n)\\s*(?:\\d+\\.\\d+)?\\s*{re.escape(titulo)}[:\\s]*",  # "1.1 Title:" pattern
            f"(?:^|\\n)\\s*{re.escape(titulo)}[:\\s]*",  # "Title:" pattern
            f"{re.escape(titulo)}[:\\s]*",  # Simple "Title:" anywhere
        ]
        
        match = None
        for pattern in patterns:
            match = re.search(pattern, texto, re.IGNORECASE)
            if match:
                break
        
        if not match:
            return None
        
        # Get text until next subsection (indicated by similar pattern or section number)
        start = match.end()
        resto = texto[start:]
        
        # Find next section/subsection marker
        proximo = re.search(r'\n\s*(?:\d+(?:\.\d+)?\s*[\-–]|\d+\.)', resto)
        if proximo:
            conteudo = resto[:proximo.start()].strip()
            return conteudo if conteudo else None
        
        conteudo = resto.strip()
        return conteudo if conteudo else None
    
    def _extrair_lista(self, texto: str) -> List[str]:
        """Extract bullet-pointed list items."""
        items = []
        
        # Handle None input
        if not texto:
            return items
        
        # Match various bullet formats: •, -, *, □, etc.
        pattern = r'(?:^|\n)\s*[•\-\*□∘]\s*(.+?)(?=\n|$)'
        matches = re.findall(pattern, texto, re.MULTILINE)
        
        items.extend([m.strip() for m in matches if m.strip()])
        
        return items
    
    def _extrair_codigo_lista(self, texto: str, prefixo: str = None) -> List[str]:
        """Extract coded items like H-codes (H200, H201) or P-codes."""
        items = []
        
        # Handle None input
        if not texto:
            return items
        
        if prefixo:
            # Search for specific code format
            pattern = f"{prefixo}\\d+[a-z]?(?:\\s*[+]\\s*{prefixo}\\d+[a-z]?)*(?:\\s*[:-]\\s*[^\\n]*)"
            matches = re.findall(pattern, texto, re.IGNORECASE)
        else:
            # Generic code pattern
            pattern = r"[HhPp]\d{2,4}[a-z]?(?:\s*[+]\s*[HhPp]\d{2,4}[a-z]?)*(?:\s*[:-]\s*[^\n]*)"
            matches = re.findall(pattern, texto)
        
        items.extend([m.strip() for m in matches if m.strip()])
        
        return items
    
    def _extrair_email(self, texto: str) -> Optional[str]:
        """Extract email address using regex."""
        pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(pattern, texto)
        return match.group(0) if match else None
    
    def _extrair_telefone(self, texto: str) -> Optional[str]:
        """Extract phone number."""
        # Pattern for international/national phone numbers
        pattern = r'(?:\+\d{1,3})?[\s.-]?\(?\d{1,4}\)?[\s.-]?\d{1,4}[\s.-]?\d{1,4}(?:[\s.-]?\d{0,4})?'
        match = re.search(pattern, texto)
        return match.group(0).strip() if match else None
    
    def _extrair_secao_1(self) -> Dict[str, Any]:
        """Extract Section 1: Product Identification"""
        texto = self._obter_texto_secao(1)
        
        return {
            'nome_produto': self._buscar_campo(texto, 'nome_produto'),
            'codigo_produto': self._buscar_campo(texto, 'codigo_produto'),
            'fabricante': self._buscar_campo(texto, 'fabricante'),
            'endereco_fabricante': self._buscar_campo(texto, 'endereco'),
            'telefone_contato': self._extrair_telefone(texto),
            'email_contato': self._extrair_email(texto),
        }
    
    def _extrair_secao_2(self) -> Dict[str, Any]:
        """Extract Section 2: Hazard Identification"""
        texto = self._obter_texto_secao(2)
        
        return {
            'classificacao_perigos': self._extrair_lista(texto),
            'categorias_perigos': self._extrair_codigo_lista(texto, 'H'),
            'elementos_pictogramas': self._extrair_lista(self._buscar_subsecao(texto, 'Pictograma')),
            'palavras_aviso': self._extrair_lista(self._buscar_subsecao(texto, 'Palavra de Aviso')),
            'indicacoes_perigo': self._extrair_codigo_lista(texto, 'H'),
        }
    
    def _extrair_secao_3(self) -> Dict[str, Any]:
        """Extract Section 3: Composition"""
        texto = self._obter_texto_secao(3)
        
        # Try to extract concentration as float
        concentracao = None
        match = re.search(r'(\d+(?:[.,]\d+)?)\s*%', texto)
        if match:
            try:
                concentracao = float(match.group(1).replace(',', '.'))
            except ValueError:
                pass
        
        return {
            'ingredientes': self._extrair_lista(texto),
            'nome_quimico': self._buscar_campo(texto, 'nome_produto'),
            'numero_cas': self._buscar_campo(texto, 'cas'),
            'concentracao_percentual': concentracao,
            'substancia_pura': 'pura' in texto,
        }
    
    def _extrair_secao_4(self) -> Dict[str, Any]:
        """Extract Section 4: First-Aid Measures"""
        texto = self._obter_texto_secao(4)
        
        return {
            'inalacao': self._buscar_subsecao(texto, 'Inalação'),
            'contato_pele': self._buscar_subsecao(texto, 'Pele'),
            'contato_olhos': self._buscar_subsecao(texto, 'Olhos'),
            'ingestao': self._buscar_subsecao(texto, 'Ingestão'),
        }
    
    def _extrair_secao_5(self) -> Dict[str, Any]:
        """Extract Section 5: Fire-Fighting Measures"""
        texto = self._obter_texto_secao(5)
        
        return {
            'meios_extincao': self._extrair_lista(self._buscar_subsecao(texto, 'Extinção')),
            'meios_nao_adequados': self._extrair_lista(self._buscar_subsecao(texto, 'Inadequado')),
            'perigos_fogo': self._buscar_subsecao(texto, 'Perigo'),
            'produtos_combustao': self._extrair_lista(self._buscar_subsecao(texto, 'Combustão')),
        }
    
    def _extrair_secao_6(self) -> Dict[str, Any]:
        """Extract Section 6: Accidental Release"""
        texto = self._obter_texto_secao(6)
        
        return {
            'precaucoes_pessoais': self._buscar_subsecao(texto, 'Precaução'),
            'medidas_ambientais': self._buscar_subsecao(texto, 'Ambiental'),
            'metodos_limpeza': self._buscar_subsecao(texto, 'Limpeza'),
        }
    
    def _extrair_secao_7(self) -> Dict[str, Any]:
        """Extract Section 7: Handling and Storage"""
        texto = self._obter_texto_secao(7)
        
        # Extract temperature ranges
        temp_min = None
        temp_max = None
        temp_match = re.search(r'(\d+)\s*(?:°C|°c|\s+c)\s*(?:a|to|–)\s*(\d+)\s*(?:°C|°c|\s+c)', texto)
        if temp_match:
            try:
                temp_min = float(temp_match.group(1))
                temp_max = float(temp_match.group(2))
            except ValueError:
                pass
        
        return {
            'medidas_prevencao': self._buscar_subsecao(texto, 'Manuseio'),
            'condicoes_armazenamento': self._buscar_subsecao(texto, 'Armazenamento'),
            'temperatura_min': temp_min,
            'temperatura_max': temp_max,
            'incompatibilidades': self._extrair_lista(self._buscar_subsecao(texto, 'Incompatível')),
        }
    
    def _extrair_secao_8(self) -> Dict[str, Any]:
        """Extract Section 8: Exposure Controls and PPE"""
        texto = self._obter_texto_secao(8)
        
        return {
            'controles_engenharia': self._extrair_lista(self._buscar_subsecao(texto, 'Engenharia')),
            'epi_olhos': self._buscar_subsecao(texto, 'Olhos'),
            'epi_maos': self._buscar_subsecao(texto, 'Mão'),
            'epi_corpo': self._buscar_subsecao(texto, 'Corpo'),
            'epi_respiratorio': self._buscar_subsecao(texto, 'Respiratório'),
        }
    
    def _extrair_secao_9(self) -> Dict[str, Any]:
        """Extract Section 9: Physical and Chemical Properties"""
        texto = self._obter_texto_secao(9)
        
        # Extract density as float
        densidade = None
        match = re.search(r'densidade[:\s]+(\d+(?:[.,]\d+)?)', texto, re.IGNORECASE)
        if match:
            try:
                densidade = float(match.group(1).replace(',', '.'))
            except ValueError:
                pass
        
        # Extract pH as float
        ph = None
        match = re.search(r'ph[:\s]+(\d+(?:[.,]\d+)?)', texto, re.IGNORECASE)
        if match:
            try:
                ph = float(match.group(1).replace(',', '.'))
            except ValueError:
                pass
        
        return {
            'aparencia': self._buscar_campo(texto, 'aspecto'),
            'odor': self._buscar_campo(texto, 'odor'),
            'ph': ph,
            'densidade': densidade,
            'ponto_fulgor': self._buscar_campo(texto, 'ponto_fulgor'),
        }
    
    def _extrair_secao_10(self) -> Dict[str, Any]:
        """Extract Section 10: Stability and Reactivity"""
        texto = self._obter_texto_secao(10)
        
        return {
            'estabilidade_quimica': self._buscar_subsecao(texto, 'Estabilidade'),
            'condicoes_evitar': self._extrair_lista(self._buscar_subsecao(texto, 'Evitar')),
            'materiais_evitar': self._extrair_lista(self._buscar_subsecao(texto, 'Incompatível')),
            'produtos_perigosos': self._extrair_lista(self._buscar_subsecao(texto, 'Decomposição')),
        }
    
    def _extrair_secao_11(self) -> Dict[str, Any]:
        """Extract Section 11: Toxicological Information"""
        texto = self._obter_texto_secao(11)
        
        return {
            'tox_aguda_oral': self._buscar_subsecao(texto, 'Oral'),
            'tox_aguda_dermica': self._buscar_subsecao(texto, 'Dérmica'),
            'tox_aguda_inalacao': self._buscar_subsecao(texto, 'Inalação'),
            'irritacao_pele': self._buscar_subsecao(texto, 'Pele'),
            'irritacao_olhos': self._buscar_subsecao(texto, 'Olhos'),
            'carcinogenicidade': self._buscar_campo(texto, 'carcinogenicidade'),
            'mutagenicidade': self._buscar_campo(texto, 'mutagenicidade'),
        }
    
    def _extrair_secao_12(self) -> Dict[str, Any]:
        """Extract Section 12: Ecological Information"""
        texto = self._obter_texto_secao(12)
        
        return {
            'toxicidade_aquatica': self._buscar_subsecao(texto, 'Aquática'),
            'persistencia_degradacao': self._buscar_subsecao(texto, 'Degradação'),
            'mobilidade_solo': self._buscar_subsecao(texto, 'Solo'),
            'perigo_ambiental': self._buscar_subsecao(texto, 'Perigo'),
        }
    
    def _extrair_secao_13(self) -> Dict[str, Any]:
        """Extract Section 13: Disposal Considerations"""
        texto = self._obter_texto_secao(13)
        
        return {
            'metodos_disposicao': self._extrair_lista(texto),
            'codigo_residuo': self._buscar_campo(texto, 'codigo_residuo'),
            'precaucoes_disposicao': self._buscar_subsecao(texto, 'Precaução'),
        }
    
    def _extrair_secao_14(self) -> Dict[str, Any]:
        """Extract Section 14: Transport Information"""
        texto = self._obter_texto_secao(14)
        
        return {
            'classificacao_transporte': self._buscar_campo(texto, 'classe_risco'),
            'numero_onu': self._buscar_campo(texto, 'numero_onu'),
            'classe_risco': self._buscar_campo(texto, 'classe_risco'),
        }
    
    def _extrair_secao_15(self) -> Dict[str, Any]:
        """Extract Section 15: Other Information"""
        texto = self._obter_texto_secao(15)
        
        # Try to extract date
        data = None
        match = re.search(r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})', texto)
        if match:
            data = f"{match.group(3)}-{match.group(2)}-{match.group(1)}"
        
        return {
            'data_preparacao': data,
            'normas_referencias': self._extrair_lista(self._buscar_subsecao(texto, 'Norma')),
            'informacoes_adicionais': self._buscar_subsecao(texto, 'Adicional'),
        }
