#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script de Teste - Motor de Cálculo de Toxicidade (Stage 3)
Testa integração com endpoints FastAPI e validação de dados
"""

import sys
import json
from pathlib import Path
from decimal import Decimal

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.toxicity_calculator import (
    ToxicityCalculator,
    ToxicityInput,
    ChemicalComponent,
)


def test_1_fator_m_alto():
    """Teste 1: Fator M Alto (> 1.0) → CLASSE I"""
    print("\n" + "=" * 80)
    print("TESTE 1: Fator M Alto (> 1.0) → CLASSE I")
    print("=" * 80)
    
    try:
        calculator = ToxicityCalculator()
        
        input_data = ToxicityInput(
            components=[
                ChemicalComponent(
                    name="Chumbo",
                    cas_number="7439-92-1",
                    concentration=Decimal("2.5"),
                    unit="mg/L"
                ),
                ChemicalComponent(
                    name="Cádmio",
                    cas_number="7440-43-9",
                    concentration=Decimal("0.8"),
                    unit="mg/L"
                )
            ],
            pH=Decimal("6.5"),
            has_pops=False,
            lgr_code="06 04 03"
        )
        
        result = calculator.calculate_toxicity(input_data)
        
        print(f"\n✓ Entrada validada")
        print(f"  Componentes: {len(input_data.components)}")
        print(f"  pH: {input_data.pH}")
        print(f"  POPs: {input_data.has_pops}")
        
        print(f"\n✓ Resultado:")
        print(f"  Classificação: {result.hazard_class}")
        print(f"  Fator M: {result.toxicity_factor_m}")
        print(f"  Propriedades: {result.hazard_properties}")
        print(f"  Explicação: {result.explanation}")
        
        assert result.hazard_class == "Classe I - Perigoso", "Deveria ser Classe I"
        print(f"\n✅ PASSOU")
        return True
    
    except Exception as e:
        print(f"\n❌ FALHOU: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_2_ph_acidico():
    """Teste 2: pH Ácido (≤ 2.0) → CLASSE I"""
    print("\n" + "=" * 80)
    print("TESTE 2: pH Ácido (≤ 2.0) → CLASSE I")
    print("=" * 80)
    
    try:
        calculator = ToxicityCalculator()
        
        input_data = ToxicityInput(
            components=[
                ChemicalComponent(
                    name="Água",
                    cas_number="7732-18-5",
                    concentration=Decimal("0.1"),
                    unit="mg/L"
                )
            ],
            pH=Decimal("1.5"),
            has_pops=False,
            lgr_code="16 06 01"
        )
        
        result = calculator.calculate_toxicity(input_data)
        
        print(f"\n✓ Entrada validada")
        print(f"  pH: {input_data.pH}")
        
        print(f"\n✓ Resultado:")
        print(f"  Classificação: {result.hazard_class}")
        print(f"  Propriedades: {result.hazard_properties}")
        print(f"  Explicação: {result.explanation}")
        
        assert result.hazard_class == "Classe I - Perigoso", "Deveria ser Classe I"
        print(f"\n✅ PASSOU")
        return True
    
    except Exception as e:
        print(f"\n❌ FALHOU: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_3_pops_detectado():
    """Teste 3: POPs Detectado → CLASSE I (prioritário)"""
    print("\n" + "=" * 80)
    print("TESTE 3: POPs Detectado → CLASSE I (prioridade máxima)")
    print("=" * 80)
    
    try:
        calculator = ToxicityCalculator()
        
        input_data = ToxicityInput(
            components=[
                ChemicalComponent(
                    name="Solo",
                    cas_number="7732-18-5",
                    concentration=Decimal("0.001"),
                    unit="mg/L"
                )
            ],
            pH=Decimal("7.0"),
            has_pops=True,  # POP presente
            lgr_code="17 05 03"
        )
        
        result = calculator.calculate_toxicity(input_data)
        
        print(f"\n✓ Entrada validada")
        print(f"  has_pops: True")
        print(f"  pH: {input_data.pH} (neutro, conforme)")
        
        print(f"\n✓ Resultado:")
        print(f"  Classificação: {result.hazard_class}")
        print(f"  Propriedades: {result.hazard_properties}")
        print(f"  Explicação: {result.explanation}")
        
        assert result.hazard_class == "Classe I - Perigoso", "Deveria ser Classe I"
        print(f"\n✅ PASSOU")
        return True
    
    except Exception as e:
        print(f"\n❌ FALHOU: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_4_conforme_classe_ii():
    """Teste 4: Conforme (Classe II)"""
    print("\n" + "=" * 80)
    print("TESTE 4: Conforme Limites → CLASSE II")
    print("=" * 80)
    
    try:
        calculator = ToxicityCalculator()
        
        input_data = ToxicityInput(
            components=[
                ChemicalComponent(
                    name="Chumbo",
                    cas_number="7439-92-1",
                    concentration=Decimal("0.5"),
                    unit="mg/L"
                )
            ],
            pH=Decimal("7.0"),
            has_pops=False,
            lgr_code="10 01 01"
        )
        
        result = calculator.calculate_toxicity(input_data)
        
        print(f"\n✓ Entrada validada")
        print(f"  Chumbo: 0.5 mg/L (limite I: 1.0)")
        print(f"  pH: {input_data.pH} (conforme)")
        print(f"  POPs: {input_data.has_pops}")
        
        print(f"\n✓ Resultado:")
        print(f"  Classificação: {result.hazard_class}")
        print(f"  Fator M: {result.toxicity_factor_m}")
        print(f"  Propriedades: {result.hazard_properties}")
        print(f"  Explicação: {result.explanation}")
        
        assert result.hazard_class == "Classe II - Não Perigoso", "Deveria ser Classe II"
        print(f"\n✅ PASSOU")
        return True
    
    except Exception as e:
        print(f"\n❌ FALHOU: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_5_cas_desconhecido():
    """Teste 5: CAS Desconhecido (ignorado com warning)"""
    print("\n" + "=" * 80)
    print("TESTE 5: CAS Desconhecido → Ignorado (sem erro)")
    print("=" * 80)
    
    try:
        calculator = ToxicityCalculator()
        
        input_data = ToxicityInput(
            components=[
                ChemicalComponent(
                    name="Substância Desconhecida",
                    cas_number="999-99-9",
                    concentration=Decimal("10.0"),
                    unit="mg/L"
                )
            ],
            pH=Decimal("7.0"),
            has_pops=False,
            lgr_code="10 01 01"
        )
        
        result = calculator.calculate_toxicity(input_data)
        
        print(f"\n✓ Entrada validada com CAS desconhecido")
        print(f"  CAS: 999-99-9 (não na tabela)")
        
        print(f"\n✓ Resultado (sem erro):")
        print(f"  Classificação: {result.hazard_class}")
        print(f"  Fator M: {result.toxicity_factor_m}")
        print(f"  Explicação: {result.explanation}")
        
        # Deveria ser Classe II pois CAS desconhecido é ignorado
        assert result.hazard_class == "Classe II - Não Perigoso", "Deveria ser Classe II"
        print(f"\n✅ PASSOU")
        return True
    
    except Exception as e:
        print(f"\n❌ FALHOU: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Executa todos os testes"""
    print("\n" + "=" * 80)
    print("SUITE DE TESTES - MOTOR DE CÁLCULO TOXICIDADE (STAGE 3)")
    print("=" * 80)
    
    tests = [
        test_1_fator_m_alto,
        test_2_ph_acidico,
        test_3_pops_detectado,
        test_4_conforme_classe_ii,
        test_5_cas_desconhecido,
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    # Resumo
    print("\n" + "=" * 80)
    print("RESUMO DOS TESTES")
    print("=" * 80)
    
    total = len(results)
    passed = sum(results)
    failed = total - passed
    
    print(f"\n✅ Passou: {passed}/{total}")
    print(f"❌ Falhou: {failed}/{total}")
    
    if failed == 0:
        print(f"\n🎉 TODOS OS TESTES PASSARAM!")
        return 0
    else:
        print(f"\n⚠️  Alguns testes falharam")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
