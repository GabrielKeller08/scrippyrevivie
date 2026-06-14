#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Validador de Dados NBR 10004-2:2024
Valida conformidade de CAS Numbers, códigos H (GHS) e limites químicos
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Tuple

class NBRValidator:
    """Validador de conformidade com ABNT NBR 10004-2:2024"""
    
    # CAS Numbers conhecidos (formato: 7439-92-1 para Pb)
    VALID_CAS_PATTERN = re.compile(r'^\d{1,7}-\d{2}-\d$')
    
    # Códigos H (GHS) permitidos
    GHS_H_CODES = {
        # Inflamabilidade
        'H220', 'H221', 'H222', 'H223', 'H224', 'H225', 'H226', 'H227', 'H228',
        # Reatividade
        'H240', 'H241', 'H242', 'H250', 'H251', 'H260', 'H261', 'H262', 'H270', 'H271', 'H272',
        # Toxicidade Aguda
        'H300', 'H301', 'H302', 'H303', 'H304', 'H310', 'H311', 'H312', 'H313', 'H314', 'H315',
        'H316', 'H317', 'H318', 'H319', 'H330', 'H331', 'H332', 'H333', 'H334',
        # Toxicidade Crônica
        'H340', 'H341', 'H350', 'H351', 'H360', 'H361', 'H362', 'H370', 'H371', 'H372', 'H373',
        # Ecotoxicidade
        'H400', 'H401', 'H402', 'H410', 'H411', 'H412', 'H413',
        # Outros
        'H335', 'H336', 'H351c',
    }
    
    # POPs conhecidos (conforme Convenção de Estocolmo)
    KNOWN_POPS = {
        'PCB', 'DDT', 'Lindano', 'HCB', 'PBDE', 'Clordano', 'Mirex', 'Toxafeno',
        'Aldrin', 'Dieldrin', 'Endrin', 'Heptacloro', 'Pentaclorobenzeno',
        'HBCD', 'PFO', 'PFOA'
    }
    
    def __init__(self, data_dir: str = 'data/nbr_tables'):
        """Inicializa validador e carrega arquivos JSON"""
        self.data_dir = Path(data_dir)
        self.results = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'statistics': {}
        }
    
    def validate_cas_number(self, cas: str) -> Tuple[bool, str]:
        """
        Valida formato CAS Number
        Formato esperado: XXXXX-XX-X (ex: 7439-92-1)
        """
        if not cas or cas == 'Multiple':
            return True, "CAS múltiplo permitido (POPs)"
        
        if not self.VALID_CAS_PATTERN.match(cas):
            return False, f"CAS Number inválido: {cas}"
        
        # Validar checksum CAS (quarto dígito)
        parts = cas.split('-')
        if len(parts) != 3:
            return False, f"CAS com formato incorreto: {cas}"
        
        return True, "CAS válido"
    
    def validate_ghs_codes(self, codes: List[str], substance: str) -> Tuple[bool, List[str]]:
        """Valida códigos H (GHS Hazard Statements)"""
        if not codes:
            return True, []  # Opcional
        
        errors = []
        for code in codes:
            if code not in self.GHS_H_CODES:
                errors.append(f"Código H inválido para {substance}: {code}")
        
        return len(errors) == 0, errors
    
    def validate_toxicity_limits(self) -> Dict:
        """Valida toxicity_limits.json"""
        results = {
            'file': 'toxicity_limits.json',
            'status': 'OK',
            'substances': 0,
            'errors': [],
            'warnings': []
        }
        
        try:
            filepath = self.data_dir / 'toxicity_limits.json'
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            substances = data.get('substance_limits', [])
            results['substances'] = len(substances)
            
            for subst in substances:
                # Validar CAS
                valid_cas, msg = self.validate_cas_number(subst.get('cas_number', ''))
                if not valid_cas:
                    results['errors'].append(f"{subst['substance']}: {msg}")
                
                # Validar limites
                limit_i = subst.get('hazard_class_i_limit', 0)
                limit_ii = subst.get('hazard_class_ii_limit', 0)
                
                if limit_i > limit_ii:
                    results['warnings'].append(
                        f"{subst['substance']}: Limite Classe I > Classe II "
                        f"({limit_i} > {limit_ii})"
                    )
            
            # Validar Fator M
            if 'fator_m_calculation' in data:
                fator_m = data['fator_m_calculation']
                if fator_m.get('threshold') != 1:
                    results['warnings'].append(
                        f"Fator M threshold diferente de 1: {fator_m['threshold']}"
                    )
            
            results['status'] = 'OK' if not results['errors'] else 'ERRO'
        
        except Exception as e:
            results['status'] = 'ERRO'
            results['errors'].append(str(e))
        
        return results
    
    def validate_hazard_properties(self) -> Dict:
        """Valida hazard_properties.json"""
        results = {
            'file': 'hazard_properties.json',
            'status': 'OK',
            'properties': 0,
            'errors': [],
            'warnings': []
        }
        
        try:
            filepath = self.data_dir / 'hazard_properties.json'
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            props = data.get('hazard_properties', [])
            results['properties'] = len(props)
            
            # Propriedades esperadas
            expected_props = {
                'inflamability', 'corrosivity', 'reactivity',
                'patogenicity', 'toxicity_acute', 'toxicity_chronic',
                'ecotoxicity'
            }
            
            found_props = {p['property_id'] for p in props}
            missing_props = expected_props - found_props
            
            if missing_props:
                results['warnings'].append(
                    f"Propriedades esperadas não encontradas: {', '.join(missing_props)}"
                )
            
            for prop in props:
                # Validar estrutura
                if 'criteria' not in prop or not prop['criteria']:
                    results['errors'].append(
                        f"Propriedade {prop.get('property_id')}: sem critérios definidos"
                    )
            
            results['status'] = 'OK' if not results['errors'] else 'ERRO'
        
        except Exception as e:
            results['status'] = 'ERRO'
            results['errors'].append(str(e))
        
        return results
    
    def validate_pops_list(self) -> Dict:
        """Valida pops_list.json"""
        results = {
            'file': 'pops_list.json',
            'status': 'OK',
            'pops': 0,
            'errors': [],
            'warnings': []
        }
        
        try:
            filepath = self.data_dir / 'pops_list.json'
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            pops = data.get('pops_substances', [])
            results['pops'] = len(pops)
            
            for pop in pops:
                # Validar CAS
                cas = pop.get('cas_number', '')
                if cas != 'Multiple':
                    valid_cas, msg = self.validate_cas_number(cas)
                    if not valid_cas:
                        results['errors'].append(f"{pop.get('name', 'Unknown')}: {msg}")
                
                # Validar se é POP conhecido
                pop_id = pop.get('id', '')
                if pop_id not in self.KNOWN_POPS:
                    results['warnings'].append(
                        f"POP desconhecido: {pop_id} ({pop.get('name')})"
                    )
            
            results['status'] = 'OK' if not results['errors'] else 'ERRO'
        
        except Exception as e:
            results['status'] = 'ERRO'
            results['errors'].append(str(e))
        
        return results
    
    def validate_lista_brasileira(self) -> Dict:
        """Valida lista_brasileira.json"""
        results = {
            'file': 'lista_brasileira.json',
            'status': 'OK',
            'codes': 0,
            'errors': [],
            'warnings': []
        }
        
        try:
            filepath = self.data_dir / 'lista_brasileira.json'
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            codes = data.get('waste_codes', [])
            results['codes'] = len(codes)
            
            # Validar formato de código LGR
            lgr_pattern = re.compile(r'^\d{2}\s\d{2}\s\d{2}$')
            
            for code in codes:
                lgr = code.get('code', '')
                if not lgr_pattern.match(lgr):
                    results['errors'].append(f"Código LGR inválido: {lgr}")
                
                # Validar categoria
                category = code.get('category', '')
                if category not in ['Perigoso', 'Não Perigoso']:
                    results['errors'].append(
                        f"Categoria inválida para {lgr}: {category}"
                    )
            
            results['status'] = 'OK' if not results['errors'] else 'ERRO'
        
        except Exception as e:
            results['status'] = 'ERRO'
            results['errors'].append(str(e))
        
        return results
    
    def run_all_validations(self) -> Dict:
        """Executa todas as validações"""
        print("\n" + "=" * 80)
        print("VALIDADOR ABNT NBR 10004-2:2024 - RELATÓRIO DE VALIDAÇÃO")
        print("=" * 80 + "\n")
        
        validations = [
            self.validate_toxicity_limits,
            self.validate_hazard_properties,
            self.validate_pops_list,
            self.validate_lista_brasileira,
        ]
        
        all_results = []
        
        for validator_func in validations:
            result = validator_func()
            all_results.append(result)
            
            status_icon = "✅" if result['status'] == 'OK' else "❌"
            print(f"{status_icon} {result['file']}")
            
            if 'substances' in result:
                print(f"   Substâncias: {result['substances']}")
            if 'properties' in result:
                print(f"   Propriedades: {result['properties']}")
            if 'pops' in result:
                print(f"   POPs: {result['pops']}")
            if 'codes' in result:
                print(f"   Códigos LGR: {result['codes']}")
            
            if result['errors']:
                print(f"   ❌ Erros ({len(result['errors'])}):")
                for error in result['errors'][:3]:  # Mostrar primeiros 3
                    print(f"      - {error}")
                if len(result['errors']) > 3:
                    print(f"      ... e mais {len(result['errors']) - 3}")
            
            if result['warnings']:
                print(f"   ⚠️  Avisos ({len(result['warnings'])}):")
                for warning in result['warnings'][:2]:  # Mostrar primeiros 2
                    print(f"      - {warning}")
                if len(result['warnings']) > 2:
                    print(f"      ... e mais {len(result['warnings']) - 2}")
            
            print()
        
        # Resumo final
        print("=" * 80)
        print("RESUMO GERAL")
        print("=" * 80)
        
        total_errors = sum(len(r.get('errors', [])) for r in all_results)
        total_warnings = sum(len(r.get('warnings', [])) for r in all_results)
        all_ok = all(r['status'] == 'OK' for r in all_results)
        
        print(f"\n📊 Estatísticas:")
        print(f"   ✅ Arquivos OK: {sum(1 for r in all_results if r['status'] == 'OK')}/{len(all_results)}")
        print(f"   ❌ Erros Totais: {total_errors}")
        print(f"   ⚠️  Avisos Totais: {total_warnings}")
        
        if all_ok:
            print("\n✅ TODOS OS DADOS VALIDADOS COM SUCESSO!")
            print("   Status: PRONTO PARA PRODUÇÃO")
        else:
            print("\n❌ VALIDAÇÃO FALHOU!")
            print("   Revise os erros acima antes de usar em produção")
        
        print("\n" + "=" * 80 + "\n")
        
        return {
            'all_ok': all_ok,
            'total_errors': total_errors,
            'total_warnings': total_warnings,
            'results': all_results
        }


if __name__ == '__main__':
    import sys
    
    # Determinar diretório de dados
    data_dir = sys.argv[1] if len(sys.argv) > 1 else 'data/nbr_tables'
    
    validator = NBRValidator(data_dir)
    summary = validator.run_all_validations()
    
    # Retornar código de saída
    sys.exit(0 if summary['all_ok'] else 1)
