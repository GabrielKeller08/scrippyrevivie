#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extrator de Dados PDF - ABNT NBR 10004-2:2024
Extrai Tabela B.2 do PDF e compara com JSON existente
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime

try:
    import pdfplumber
except ImportError:
    print("❌ Instale: pip install pdfplumber")
    exit(1)


class PDFExtractor:
    """Extrator de dados da Tabela B.2"""
    
    def __init__(self, pdf_path: str, json_path: str):
        self.pdf_path = Path(pdf_path)
        self.json_path = Path(json_path)
        self.extracted = []
        self.existing = {}
    
    def validate_paths(self) -> bool:
        """Valida caminhos"""
        if not self.pdf_path.exists():
            print(f"❌ PDF não encontrado: {self.pdf_path}")
            return False
        if not self.json_path.exists():
            print(f"❌ JSON não encontrado: {self.json_path}")
            return False
        return True
    
    def load_json(self) -> bool:
        """Carrega JSON existente"""
        try:
            with open(self.json_path, 'r', encoding='utf-8') as f:
                self.existing = json.load(f)
            print(f"✅ JSON carregado: {len(self.existing.get('substance_limits', []))} substâncias")
            return True
        except Exception as e:
            print(f"❌ Erro: {e}")
            return False
    
    def extract_pdf(self) -> bool:
        """Extrai dados do PDF"""
        try:
            print(f"\n📄 Abrindo: {self.pdf_path.name}")
            
            with pdfplumber.open(self.pdf_path) as pdf:
                print(f"📊 Páginas: {len(pdf.pages)}\n")
                
                table_found = False
                
                for page_num, page in enumerate(pdf.pages, 1):
                    tables = page.extract_tables()
                    
                    if tables:
                        for table in tables:
                            if self._is_table_b2(table):
                                table_found = True
                                print(f"🎯 Tabela B.2 encontrada (página {page_num})\n")
                                self._parse_table(table)
                
                if not table_found:
                    print("❌ Tabela B.2 não encontrada no PDF")
                    return False
                
                return True
        
        except Exception as e:
            print(f"❌ Erro ao ler PDF: {e}")
            return False
    
    def _is_table_b2(self, table: List[List]) -> bool:
        """Verifica se é a Tabela B.2"""
        if not table or len(table) < 2:
            return False
        
        first_row = ' '.join(str(cell).lower() for cell in table[0] if cell)
        
        keywords = ['substância', 'concentração', 'limite', 'cas', 'hazard']
        return any(kw in first_row for kw in keywords)
    
    def _parse_table(self, table: List[List]) -> None:
        """Parse da tabela B.2"""
        for row_idx, row in enumerate(table[3:], 3):  # Skip headers
            if not row or all(not cell for cell in row):
                continue
            
            try:
                if len(row) >= 5:
                    substance = str(row[0]).strip() if row[0] else None
                    cas = str(row[1]).strip() if row[1] else None
                    limit_i = row[2]
                    limit_ii = row[3]
                    unit = str(row[4]).strip() if row[4] else 'mg/L'
                    method = str(row[5]).strip() if len(row) > 5 and row[5] else 'ABNT NBR 10005'
                    
                    # Converter limites
                    try:
                        limit_i_val = float(re.sub(r'[^\d.]', '', str(limit_i)))
                        limit_ii_val = float(re.sub(r'[^\d.]', '', str(limit_ii)))
                    except:
                        continue
                    
                    if substance and cas and limit_i_val >= 0:
                        self.extracted.append({
                            'substance': substance,
                            'cas_number': cas,
                            'hazard_class_i_limit': limit_i_val,
                            'hazard_class_ii_limit': limit_ii_val,
                            'unit': unit,
                            'measurement_method': method,
                            'notes': 'Extraído de ABNT NBR 10004-2:2024 Tabela B.2'
                        })
            
            except Exception as e:
                pass
    
    def compare_with_existing(self) -> Dict:
        """Compara dados extraídos com JSON existente"""
        comparison = {
            'matches': [],
            'differences': [],
            'new_in_pdf': [],
            'missing_in_pdf': []
        }
        
        existing_dict = {s['cas_number']: s for s in self.existing.get('substance_limits', [])}
        extracted_dict = {s['cas_number']: s for s in self.extracted}
        
        # Comparar
        for cas, extracted in extracted_dict.items():
            if cas in existing_dict:
                existing = existing_dict[cas]
                
                # Verificar diferenças
                if (extracted['hazard_class_i_limit'] == existing['hazard_class_i_limit'] and
                    extracted['hazard_class_ii_limit'] == existing['hazard_class_ii_limit']):
                    
                    comparison['matches'].append({
                        'substance': extracted['substance'],
                        'cas': cas,
                        'status': '✅ CORRETO'
                    })
                else:
                    comparison['differences'].append({
                        'substance': extracted['substance'],
                        'cas': cas,
                        'json_i': existing['hazard_class_i_limit'],
                        'json_ii': existing['hazard_class_ii_limit'],
                        'pdf_i': extracted['hazard_class_i_limit'],
                        'pdf_ii': extracted['hazard_class_ii_limit'],
                        'status': '⚠️  DIFERENTE'
                    })
            else:
                comparison['new_in_pdf'].append({
                    'substance': extracted['substance'],
                    'cas': cas,
                    'status': '🔴 NOVO NO PDF'
                })
        
        # Verificar faltando
        for cas, existing in existing_dict.items():
            if cas not in extracted_dict:
                comparison['missing_in_pdf'].append({
                    'substance': existing['substance'],
                    'cas': cas,
                    'status': '❓ FALTANDO NO PDF'
                })
        
        return comparison
    
    def generate_report(self, comparison: Dict) -> str:
        """Gera relatório de comparação"""
        report = f"\n{'=' * 80}\n"
        report += "RELATÓRIO DE COMPARAÇÃO - PDF vs JSON\n"
        report += f"{'=' * 80}\n"
        report += f"Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        # Resumo
        report += "📊 RESUMO\n"
        report += f"  • Substâncias extraídas do PDF: {len(self.extracted)}\n"
        report += f"  • Substâncias no JSON: {len(self.existing.get('substance_limits', []))}\n"
        report += f"  • Correspondências: {len(comparison['matches'])}\n"
        report += f"  • Diferenças detectadas: {len(comparison['differences'])}\n"
        report += f"  • Novos no PDF: {len(comparison['new_in_pdf'])}\n"
        report += f"  • Faltando no PDF: {len(comparison['missing_in_pdf'])}\n\n"
        
        # Correspondências
        if comparison['matches']:
            report += "✅ SUBSTÂNCIAS CORRETAS\n"
            report += "-" * 80 + "\n"
            for item in comparison['matches'][:5]:
                report += f"  ✅ {item['substance']} ({item['cas']})\n"
            if len(comparison['matches']) > 5:
                report += f"  ... e mais {len(comparison['matches']) - 5}\n\n"
            else:
                report += "\n"
        
        # Diferenças
        if comparison['differences']:
            report += "⚠️  SUBSTÂNCIAS COM VALORES DIFERENTES\n"
            report += "-" * 80 + "\n"
            for item in comparison['differences']:
                report += f"  ⚠️  {item['substance']} ({item['cas']})\n"
                report += f"      JSON:  Classe I = {item['json_i']} | Classe II = {item['json_ii']}\n"
                report += f"      PDF:   Classe I = {item['pdf_i']} | Classe II = {item['pdf_ii']}\n"
                report += f"      ➜ ATUALIZAR JSON PARA VALORES DO PDF\n\n"
        
        # Novos
        if comparison['new_in_pdf']:
            report += "🔴 SUBSTÂNCIAS NOVAS NO PDF\n"
            report += "-" * 80 + "\n"
            for item in comparison['new_in_pdf']:
                report += f"  🔴 {item['substance']} ({item['cas']})\n"
            report += "\n"
        
        # Faltando
        if comparison['missing_in_pdf']:
            report += "❓ SUBSTÂNCIAS FALTANDO NO PDF\n"
            report += "-" * 80 + "\n"
            for item in comparison['missing_in_pdf']:
                report += f"  ❓ {item['substance']} ({item['cas']})\n"
            report += "\n"
        
        report += "=" * 80 + "\n"
        
        return report
    
    def save_results(self, output_dir: str = 'data/nbr_tables') -> None:
        """Salva resultados"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Salvar dados extraídos
        pdf_file = output_path / 'toxicity_limits_from_pdf.json'
        data = {
            'source': 'ABNT NBR 10004-2:2024 Tabela B.2',
            'description': 'Limites de Concentração - Dados extraídos do PDF',
            'substance_limits': self.extracted,
            'extraction_date': datetime.now().isoformat(),
            'total_substances': len(self.extracted)
        }
        
        with open(pdf_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ Dados salvos: {pdf_file}")
        
        # Salvar relatório
        comparison = self.compare_with_existing()
        report = self.generate_report(comparison)
        
        report_file = output_path / 'pdf_extraction_report.md'
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ Relatório salvo: {report_file}")
        
        # Print relatório
        print(report)


def main():
    """Função principal"""
    print("\n" + "=" * 80)
    print("EXTRATOR DE DADOS - ABNT NBR 10004-2:2024")
    print("=" * 80)
    
    pdf_path = r'c:\Users\Gustavo\Desktop\ReviveAmbiental\docs\norm\815837726-ABNT-NBR-10004-2-2024.pdf'
    json_path = r'c:\Users\Gustavo\Desktop\ReviveAmbiental\data\nbr_tables\toxicity_limits.json'
    
    extractor = PDFExtractor(pdf_path, json_path)
    
    if not extractor.validate_paths():
        return
    
    if not extractor.load_json():
        return
    
    if not extractor.extract_pdf():
        return
    
    extractor.save_results()


if __name__ == '__main__':
    main()