#!/usr/bin/env python3
"""
Script de Busca Semântica com RAG (Retrieval-Augmented Generation)
Utiliza LangChain para mapear descrições de resíduos para códigos NBR

Baseado em: ABNT NBR 10004:2024 - Anexo A (Lista Brasileira de Resíduos)
"""

import json
import logging
import os
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from difflib import SequenceMatcher

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

# Dependências (instalar com: pip install langchain sentence-transformers python-dotenv)
try:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain.vectorstores import FAISS
    from langchain.embeddings import HuggingFaceEmbeddings
    from langchain.chains import RetrievalQA
    from langchain.llms import OpenAI
    from langchain.prompts import PromptTemplate
    from dotenv import load_dotenv
    LANGCHAIN_AVAILABLE = True
except ImportError:
    logger.warning("LangChain dependencies not fully installed. Some features may be limited.")
    LANGCHAIN_AVAILABLE = False


@dataclass
class WasteCode:
    """Classe para representar um código de resíduo NBR."""
    code: str
    description: str
    origin: str
    category: str
    pops_concern: bool
    notes: str


class WasteCodeSearcher:
    """Motor de busca semântica para códigos de resíduos NBR."""
    
    def __init__(self, data_path: Optional[Path] = None):
        """
        Inicializa o motor de busca.
        
        Args:
            data_path: Caminho para o arquivo JSON com códigos de resíduos
        """
        self.waste_codes: List[WasteCode] = []
        self.vector_store = None
        self.retriever = None
        
        if data_path is None:
            data_path = Path(__file__).parent.parent / "data" / "nbr_tables" / "lista_brasileira.json"
        
        self._load_waste_codes(data_path)
        
        if LANGCHAIN_AVAILABLE:
            self._initialize_vector_store()
    
    def _load_waste_codes(self, json_path: Path) -> None:
        """Carrega códigos de resíduos do JSON."""
        if not json_path.exists():
            logger.error(f"Arquivo não encontrado: {json_path}")
            return
        
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for item in data.get('waste_codes', []):
                code = WasteCode(
                    code=item['code'],
                    description=item['description'],
                    origin=item['origin'],
                    category=item['category'],
                    pops_concern=item.get('pops_concern', False),
                    notes=item.get('notes', '')
                )
                self.waste_codes.append(code)
            
            logger.info(f"✅ Carregados {len(self.waste_codes)} códigos de resíduos NBR")
        
        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"❌ Erro ao carregar JSON: {e}")
    
    def _initialize_vector_store(self) -> None:
        """Inicializa o vector store com embeddings."""
        if not self.waste_codes:
            logger.warning("❌ Nenhum código de resíduo carregado")
            return
        
        try:
            # Preparar textos para embeddings
            documents = []
            for code in self.waste_codes:
                text = f"""
                Código: {code.code}
                Descrição: {code.description}
                Origem: {code.origin}
                Categoria: {code.category}
                POPs: {code.pops_concern}
                Notas: {code.notes}
                """.strip()
                documents.append(text)
            
            # Criar embeddings usando Hugging Face (sem API keys)
            embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/distiluse-base-multilingual-case-sensitive-v2"
            )
            
            # Criar vector store FAISS
            self.vector_store = FAISS.from_texts(documents, embeddings)
            self.retriever = self.vector_store.as_retriever(
                search_type="similarity",
                search_kwargs={"k": 3}
            )
            
            logger.info("✅ Vector store inicializado com sucesso")
        
        except Exception as e:
            logger.error(f"❌ Erro ao inicializar vector store: {e}")
            self.vector_store = None
    
    def _calc_string_similarity(self, a: str, b: str) -> float:
        """
        Calcula similaridade entre duas strings usando SequenceMatcher.
        
        Args:
            a: Primeira string
            b: Segunda string
            
        Returns:
            Score de similaridade 0-1
        """
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()
    
    def search_by_similarity(self, description: str) -> List[Tuple[WasteCode, float]]:
        """
        Busca por similaridade usando múltiplas estratégias.
        
        Args:
            description: Descrição do resíduo
            
        Returns:
            Lista de tuplas (WasteCode, score_similaridade) ordenada por score
        """
        if not self.waste_codes:
            logger.warning("❌ Nenhum código carregado para busca")
            return []
        
        description_lower = description.lower()
        description_words = set(description_lower.split())
        
        # Remover stop words e palavras muito curtas
        description_words = {w for w in description_words if len(w) > 2}
        
        results = []
        
        for code in self.waste_codes:
            # Normalizar todos os textos do código
            desc_lower = code.description.lower()
            origin_lower = code.origin.lower()
            notes_lower = code.notes.lower()
            
            # Estratégia 1: Matching exato de substrings
            substring_score = 0.0
            if any(word in description_lower for word in description_words if len(word) > 4):
                substring_score = 0.5
            
            # Estratégia 2: Similaridade da descrição (peso maior)
            desc_similarity = self._calc_string_similarity(description, code.description)
            
            # Estratégia 3: Similaridade da origem
            origin_similarity = self._calc_string_similarity(description, code.origin)
            
            # Estratégia 4: Similaridade das notas (pode ter pista importante)
            notes_similarity = self._calc_string_similarity(description, code.notes) if code.notes else 0.0
            
            # Estratégia 5: Contagem de palavras-chave
            full_text = f"{desc_lower} {origin_lower} {notes_lower}"
            word_matches = sum(1 for word in description_words if word in full_text)
            word_match_score = min(word_matches / max(len(description_words), 1), 1.0)
            
            # Calcular score ponderado
            # Descrição é mais importante (peso 0.5)
            # Origem é importante (peso 0.25)
            # Notas podem ter pistas (peso 0.1)
            # Substring e word matching (peso 0.1)
            score = (
                desc_similarity * 0.50 +
                origin_similarity * 0.25 +
                notes_similarity * 0.10 +
                word_match_score * 0.10 +
                substring_score * 0.05
            )
            
            if score > 0.1:  # Threshold mínimo
                results.append((code, score))
                logger.debug(f"  {code.code}: score={score:.3f} | desc={desc_similarity:.3f} | origin={origin_similarity:.3f}")
        
        # Ordenar por score descendente
        results.sort(key=lambda x: x[1], reverse=True)
        
        logger.info(f"🔍 Busca encontrou {len(results)} candidatos")
        return results[:5]  # Retornar top 5
    
    def search_with_rag(self, description: str) -> Optional[Dict]:
        """
        Busca usando RAG com LangChain (requer OpenAI API key).
        
        Args:
            description: Descrição do resíduo
            
        Returns:
            Dicionário com código sugerido e justificativa
        """
        if not LANGCHAIN_AVAILABLE or not self.retriever:
            logger.warning("⚠️  LangChain ou vector store não disponível. Usando busca simples.")
            return self._search_fallback(description)
        
        try:
            # Verificar se há API key
            if not os.getenv('OPENAI_API_KEY'):
                logger.warning("⚠️  OPENAI_API_KEY não configurada. Usando fallback.")
                return self._search_fallback(description)
            
            # Prompt do sistema que impeça alucinações
            system_prompt = """
            Você é um especialista em classificação de resíduos conforme ABNT NBR 10004:2024.
            
            REGRAS RIGOROSAS:
            1. Você DEVE usar APENAS os códigos fornecidos nos documentos recuperados
            2. NUNCA invente ou sugira códigos que não estejam nos documentos
            3. Se não encontrar um match com confiança > 70%, responda "Solicitar Análise Laboratorial"
            4. Sempre justifique sua escolha com base nos critérios: descrição, origem, categoria
            5. Mencione se o resíduo é Perigoso ou Não Perigoso
            6. Se houver risco de POPs, SEMPRE mencione isso
            
            Formato de resposta:
            CÓDIGO SUGERIDO: [XX XX XX]
            DESCRIÇÃO NBR: [descrição do código]
            JUSTIFICATIVA: [explique por que este código se encaixa]
            CONFIANÇA: [baixa/média/alta]
            CATEGORÍA: [Perigoso/Não Perigoso]
            
            Se não puder sugerir um código com segurança:
            RECOMENDAÇÃO: Solicitar Análise Laboratorial
            MOTIVO: [explique por que]
            """
            
            prompt_template = PromptTemplate(
                input_variables=["context", "question"],
                template=f"""{system_prompt}

            DOCUMENTOS RECUPERADOS:
            {{context}}
            
            DESCRIÇÃO DO RESÍDUO:
            {{question}}
            """
            )
            
            # Criar chain RAG
            llm = OpenAI(temperature=0, model_name="gpt-3.5-turbo")
            qa_chain = RetrievalQA.from_chain_type(
                llm=llm,
                chain_type="stuff",
                retriever=self.retriever,
                chain_type_kwargs={"prompt": prompt_template},
                return_source_documents=True
            )
            
            # Executar busca
            result = qa_chain({"query": description})
            
            return {
                "method": "RAG",
                "response": result["result"],
                "source_documents": result.get("source_documents", [])
            }
        
        except Exception as e:
            logger.error(f"❌ Erro na busca RAG: {e}")
            return self._search_fallback(description)
    
    def _search_fallback(self, description: str) -> Dict:
        """
        Busca alternativa quando LangChain/OpenAI não estão disponíveis.
        
        Args:
            description: Descrição do resíduo
            
        Returns:
            Dicionário com resultado
        """
        logger.info("📊 Usando busca por similaridade (fallback)")
        
        results = self.search_by_similarity(description)
        
        if not results:
            logger.warning("❌ Nenhum código encontrado")
            return {
                "method": "fallback",
                "status": "não_encontrado",
                "recommendation": "Solicitar Análise Laboratorial",
                "reason": "Nenhum código NBR se encaixa com a descrição fornecida"
            }
        
        top_result, score = results[0]
        
        # Determinar nível de confiança
        if score > 0.7:
            confidence = "alta"
        elif score > 0.4:
            confidence = "média"
        else:
            confidence = "baixa"
        
        logger.info(f"✅ Top match: {top_result.code} ({confidence}, score={score:.3f})")
        
        # Se confiança baixa, recomendar análise
        if confidence == "baixa":
            return {
                "method": "fallback",
                "status": "baixa_confiança",
                "recommendation": "Solicitar Análise Laboratorial",
                "reason": "Baixa correspondência com códigos conhecidos",
                "candidates": [
                    {
                        "code": code.code,
                        "description": code.description,
                        "score": round(s, 3)
                    }
                    for code, s in results
                ]
            }
        
        return {
            "method": "fallback",
            "status": "sucesso",
            "code": top_result.code,
            "description": top_result.description,
            "origin": top_result.origin,
            "category": top_result.category,
            "pops_concern": top_result.pops_concern,
            "confidence": confidence,
            "similarity_score": round(score, 3),
            "justification": f"Correspondência com '{top_result.description}' (origem: {top_result.origin})",
            "alternative_codes": [
                {
                    "code": code.code,
                    "description": code.description,
                    "score": round(s, 3)
                }
                for code, s in results[1:] if s > 0.2
            ]
        }
    
    def classify_waste(self, description: str) -> Dict:
        """
        Interface principal para classificação de resíduos.
        
        Args:
            description: Descrição do resíduo
            
        Returns:
            Resultado da classificação
        """
        logger.info(f"🔎 Classificando: '{description}'")
        
        # Tentar RAG primeiro, fallback para busca simples
        if LANGCHAIN_AVAILABLE and os.getenv('OPENAI_API_KEY'):
            result = self.search_with_rag(description)
            if result and result.get("status") != "erro":
                return result
        
        # Usar fallback
        return self._search_fallback(description)


def main():
    """Função principal para testes interativos."""
    
    # Carregar variáveis de ambiente
    if LANGCHAIN_AVAILABLE:
        load_dotenv()
    
    # Inicializar searcher
    searcher = WasteCodeSearcher()
    
    # Exemplos de teste
    test_descriptions = [
        "Lodo de tratamento de efluentes contendo cromo",
        "Cinzas de combustão de carvão",
        "Resíduos oleosos de processo metalúrgico",
        "Solo contaminado com chumbo de obra civil",
        "Borracha descartada de pneumáticos",
        "Resíduos de dessulfuração de petróleo",
    ]
    
    print("\n" + "=" * 80)
    print("MOTOR DE BUSCA SEMÂNTICA - CLASSIFICAÇÃO DE RESÍDUOS NBR")
    print("=" * 80)
    
    for description in test_descriptions:
        print(f"\n📝 Descrição: {description}")
        print("-" * 80)
        
        result = searcher.classify_waste(description)
        
        if result["status"] == "sucesso":
            print(f"✅ Código: {result['code']}")
            print(f"   Descrição NBR: {result['description']}")
            print(f"   Origem: {result['origin']}")
            print(f"   Categoria: {result['category']}")
            print(f"   Confiança: {result['confidence']} ({result['similarity_score']})")
            print(f"   Justificativa: {result['justification']}")
            
            if result.get('pops_concern'):
                print("   ⚠️  ALERTA: Possível presença de POPs")
            
            if result.get("alternative_codes"):
                print(f"   Alternativas:")
                for alt in result["alternative_codes"]:
                    print(f"     - {alt['code']}: {alt['description']} ({alt['score']})")
        
        elif result["status"] == "baixa_confiança":
            print(f"⚠️  RECOMENDAÇÃO: {result['recommendation']}")
            print(f"   Motivo: {result['reason']}")
            if result.get("candidates"):
                print(f"   Possibilidades:")
                for cand in result["candidates"]:
                    print(f"     - {cand['code']}: {cand['description']} ({cand['score']})")
        
        else:
            print(f"❌ {result['recommendation']}")
            print(f"   Motivo: {result['reason']}")
        
        print()


if __name__ == "__main__":
    main()
