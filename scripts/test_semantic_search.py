#!/usr/bin/env python3
"""
Script de Teste - Busca Semântica com LangChain
Valida funcionamento do motor RAG
"""

import sys
from pathlib import Path
import json

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.semantic_search_rag import WasteCodeSearcher

def print_test_header(test_num: int, description: str) -> None:
    """Imprime cabeçalho do teste."""
    print("\n" + "=" * 80)
    print(f"TESTE {test_num}: {description}")
    print("=" * 80)


def print_result(result: dict) -> None:
    """Formata resultado para exibição."""
    print(f"\n📝 Descrição entrada: (da query)")
    print(f"Status: {result.get('status', 'desconhecido')}")
    
    if result.get("status") == "sucesso":
        print(f"✅ Código encontrado: {result['code']}")
        print(f"   Descrição NBR: {result['description']}")
        print(f"   Origem: {result['origin']}")
        print(f"   Categoria: {result['category']}")
        print(f"   Confiança: {result['confidence'].upper()}")
        print(f"   Score: {result['similarity_score']:.3f}")
        print(f"   Justificativa: {result['justification']}")
        
        if result.get('pops_concern'):
            print(f"   ⚠️  ALERTA: Contém ou pode conter POPs")
        
        if result.get('alternative_codes'):
            print(f"\n   Códigos alternativos:")
            for alt in result['alternative_codes']:
                print(f"     • {alt['code']}: {alt['description']} ({alt['score']:.3f})")
    
    elif result.get("status") == "baixa_confiança":
        print(f"⚠️  Confiança baixa")
        print(f"   Recomendação: {result['recommendation']}")
        print(f"   Motivo: {result['reason']}")
        
        if result.get('candidates'):
            print(f"   Possibilidades:")
            for cand in result['candidates']:
                print(f"     • {cand['code']}: {cand['description']} ({cand['score']:.3f})")
    
    else:
        print(f"❌ Não encontrado")
        print(f"   Recomendação: {result['recommendation']}")
        print(f"   Motivo: {result['reason']}")


def test_1_cromo_efluente():
    """Teste 1: Busca com cromo em efluentes."""
    print_test_header(1, "Cromo em Efluentes (deve encontrar match)")
    
    searcher = WasteCodeSearcher()
    description = "Lodo de tratamento de efluentes contendo cromo"
    
    print(f"Buscando: '{description}'")
    result = searcher.classify_waste(description)
    print_result(result)
    
    # Validações
    assert result['status'] in ['sucesso', 'baixa_confiança'], "Deveria encontrar algo"
    print("✅ PASSOU")


def test_2_combustao_carvao():
    """Teste 2: Cinzas de combustão (deve encontrar match exato)."""
    print_test_header(2, "Cinzas de Combustão de Carvão (match direto)")
    
    searcher = WasteCodeSearcher()
    description = "Cinzas de combustão de carvão"
    
    print(f"Buscando: '{description}'")
    result = searcher.classify_waste(description)
    print_result(result)
    
    # Validações
    assert result['status'] == 'sucesso', "Deveria encontrar match direto"
    assert result['code'] == '10 01 01', "Deveria ser código 10 01 01"
    print("✅ PASSOU")


def test_3_hidrocarb_petrol():
    """Teste 3: Hidrocarbonetos de petróleo."""
    print_test_header(3, "Resíduos Oleosos de Petróleo")
    
    searcher = WasteCodeSearcher()
    description = "Resíduos oleosos de processo de refino de petróleo"
    
    print(f"Buscando: '{description}'")
    result = searcher.classify_waste(description)
    print_result(result)
    
    # Validações
    assert result['status'] in ['sucesso', 'baixa_confiança'], "Deveria encontrar algo"
    print("✅ PASSOU")


def test_4_resid_desconhecido():
    """Teste 4: Resíduo totalmente desconhecido."""
    print_test_header(4, "Resíduo Desconhecido (deve recomendar análise)")
    
    searcher = WasteCodeSearcher()
    description = "Xyzabc pqrstu defghij mysterium"
    
    print(f"Buscando: '{description}'")
    result = searcher.classify_waste(description)
    print_result(result)
    
    # Validações
    assert result['recommendation'] == 'Solicitar Análise Laboratorial', "Deveria recomendar análise"
    assert 'Solicitar' in result['recommendation'], "Deveria ter proteção contra alucinações"
    print("✅ PASSOU - Proteção contra alucinações funcionando!")


def test_5_borracha_pneum():
    """Teste 5: Borracha de pneumáticos (pode não estar em lista_brasileira)."""
    print_test_header(5, "Borracha Descartada (pode ter baixa confiança)")
    
    searcher = WasteCodeSearcher()
    description = "Borracha descartada de pneumáticos usados"
    
    print(f"Buscando: '{description}'")
    result = searcher.classify_waste(description)
    print_result(result)
    
    # Validações
    if result['status'] != 'sucesso':
        assert result['recommendation'] == 'Solicitar Análise Laboratorial', "Deveria recomendar análise se não encontrar"
        print("✅ PASSOU - Sistema não inventou código")
    else:
        print("✅ PASSOU - Encontrou match")


def test_6_dessulfuracao():
    """Teste 6: Dessulfuração."""
    print_test_header(6, "Resíduos de Dessulfuração")
    
    searcher = WasteCodeSearcher()
    description = "Resíduos de dessulfuração de petróleo"
    
    print(f"Buscando: '{description}'")
    result = searcher.classify_waste(description)
    print_result(result)
    
    # Validações
    assert result['status'] in ['sucesso', 'baixa_confiança'], "Deveria encontrar algo"
    print("✅ PASSOU")


def test_7_metals():
    """Teste 7: Resíduos de processos de laminação."""
    print_test_header(7, "Resíduos de Processamento de Metais")
    
    searcher = WasteCodeSearcher()
    description = "Resíduos de processos de trefilação e laminação de metais"
    
    print(f"Buscando: '{description}'")
    result = searcher.classify_waste(description)
    print_result(result)
    
    # Validações
    assert result['status'] in ['sucesso', 'baixa_confiança'], "Deveria encontrar algo"
    print("✅ PASSOU")


def test_8_stats():
    """Teste 8: Verificar estatísticas."""
    print_test_header(8, "Estatísticas da Base de Dados")
    
    searcher = WasteCodeSearcher()
    
    print(f"Total de códigos NBR carregados: {len(searcher.waste_codes)}")
    
    # Contar por categoria
    categories = {}
    for code in searcher.waste_codes:
        cat = code.category
        categories[cat] = categories.get(cat, 0) + 1
    
    print(f"\nDistribuição por categoria:")
    for cat, count in categories.items():
        print(f"  • {cat}: {count}")
    
    # Contar POPs
    pops_count = sum(1 for code in searcher.waste_codes if code.pops_concern)
    print(f"\nCódigos com risco de POPs: {pops_count}")
    
    # Validações
    assert len(searcher.waste_codes) > 0, "Deveria ter códigos carregados"
    print("\n✅ PASSOU - Base de dados carregada corretamente")


def main():
    """Executa suite de testes."""
    print("\n" + "=" * 80)
    print("SUITE DE TESTES - BUSCA SEMÂNTICA COM RAG")
    print("=" * 80)
    
    tests = [
        ("test_1_cromo_efluente", test_1_cromo_efluente),
        ("test_2_combustao_carvao", test_2_combustao_carvao),
        ("test_3_hidrocarb_petrol", test_3_hidrocarb_petrol),
        ("test_4_resid_desconhecido", test_4_resid_desconhecido),
        ("test_5_borracha_pneum", test_5_borracha_pneum),
        ("test_6_dessulfuracao", test_6_dessulfuracao),
        ("test_7_metals", test_7_metals),
        ("test_8_stats", test_8_stats),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            test_func()
            passed += 1
        except AssertionError as e:
            print(f"\n❌ FALHOU: {e}")
            failed += 1
        except Exception as e:
            print(f"\n❌ ERRO: {e}")
            failed += 1
    
    # Resumo
    print("\n" + "=" * 80)
    print("RESUMO DOS TESTES")
    print("=" * 80)
    print(f"\n✅ Passou: {passed}/{len(tests)}")
    print(f"❌ Falhou: {failed}/{len(tests)}")
    
    if failed == 0:
        print(f"\n🎉 TODOS OS TESTES PASSARAM!")
        print("✨ Motor de busca semântica está operacional!")
        return 0
    else:
        print(f"\n⚠️  Alguns testes falharam")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
