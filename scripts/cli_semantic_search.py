#!/usr/bin/env python3
"""
CLI Interativa para Busca Semântica de Códigos NBR
"""

import sys
from pathlib import Path

# Adicionar ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.semantic_search_rag import WasteCodeSearcher
import json


def print_header():
    """Imprime cabeçalho."""
    print("\n" + "=" * 80)
    print("🔍 BUSCA SEMÂNTICA - CLASSIFICAÇÃO DE RESÍDUOS NBR 10004:2024")
    print("=" * 80)
    print("\nDigite uma descrição do resíduo para buscar o código mais próximo.")
    print("Digite 'sair' para encerrar ou 'exemplos' para ver exemplos.\n")


def print_result(result: dict) -> None:
    """Formata e imprime resultado."""
    
    if result.get("status") == "sucesso":
        print(f"\n✅ RESULTADO:")
        print(f"   Código NBR: {result['code']}")
        print(f"   Descrição: {result['description']}")
        print(f"   Origem: {result['origin']}")
        print(f"   Categoria: {result['category']}")
        print(f"   Confiança: {result['confidence'].upper()} ({result['similarity_score']*100:.1f}%)")
        print(f"   Justificativa: {result['justification']}")
        
        if result.get('pops_concern'):
            print("   ⚠️  ALERTA: Possível presença de POPs (Poluentes Orgânicos Persistentes)")
        
        if result.get("alternative_codes"):
            print(f"\n   Outras opções:")
            for alt in result["alternative_codes"]:
                print(f"     • {alt['code']}: {alt['description']} ({alt['score']*100:.1f}%)")
    
    elif result["status"] == "baixa_confiança":
        print(f"\n⚠️  CONFIANÇA BAIXA")
        print(f"   Recomendação: {result['recommendation']}")
        print(f"   Motivo: {result['reason']}")
        
        if result.get("candidates"):
            print(f"\n   Possibilidades encontradas:")
            for cand in result["candidates"]:
                print(f"     • {cand['code']}: {cand['description']} ({cand['score']*100:.1f}%)")
    
    else:
        print(f"\n❌ NÃO ENCONTRADO")
        print(f"   Recomendação: {result.get('recommendation', 'Solicitar Análise Laboratorial')}")
        print(f"   Motivo: {result.get('reason', 'Nenhum código se encaixa com precisão')}")


def show_examples():
    """Mostra exemplos de uso."""
    examples = [
        "Lodo de tratamento de efluentes contendo cromo",
        "Cinzas de combustão de carvão",
        "Resíduos oleosos de processo metalúrgico",
        "Borracha descartada de pneumáticos",
        "Solo contaminado com chumbo de obra civil",
    ]
    
    print("\n📚 EXEMPLOS DE DESCRIÇÕES:")
    for i, example in enumerate(examples, 1):
        print(f"   {i}. {example}")


def main():
    """Loop principal interativo."""
    
    print_header()
    
    # Inicializar searcher
    print("⏳ Carregando base de dados NBR...")
    searcher = WasteCodeSearcher()
    print("✅ Base de dados carregada!\n")
    
    while True:
        try:
            # Input do usuário
            user_input = input("🤔 Descreva o resíduo (ou 'sair'/'exemplos'): ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == 'sair':
                print("\n👋 Até logo!\n")
                break
            
            if user_input.lower() == 'exemplos':
                show_examples()
                continue
            
            # Processar entrada
            result = searcher.classify_waste(user_input)
            print_result(result)
        
        except KeyboardInterrupt:
            print("\n\n👋 Interrompido pelo usuário")
            break
        except Exception as e:
            print(f"\n❌ Erro: {e}")


if __name__ == "__main__":
    main()
