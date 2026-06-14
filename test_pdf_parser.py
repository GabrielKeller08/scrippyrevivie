"""
Test script for PDF Parser endpoints.
Tests parsing capabilities with real FDS PDFs.
"""

import asyncio
import sys
from pathlib import Path
import json

# Add workspace to path
sys.path.insert(0, str(Path(__file__).parent))

from pdf_parser import FDSParser


def test_pdf_parser():
    """Test PDF parser with example FDS files."""
    
    test_pdfs = [
        "docs/examples/FDSR BORRACHA.pdf",
        "docs/examples/FDS-CIMENTO-PORTLAND-CAUCAIA.pdf",
        "docs/examples/0-FDS_Acido-Sulfurico.pdf",
    ]
    
    parser = FDSParser()
    
    print("=" * 80)
    print("TESTE DO PARSER DE FDS")
    print("=" * 80)
    
    for pdf_path in test_pdfs:
        full_path = Path(pdf_path)
        
        if not full_path.exists():
            print(f"\n❌ Arquivo não encontrado: {pdf_path}")
            continue
        
        print(f"\n{'=' * 80}")
        print(f"Processando: {full_path.name}")
        print(f"{'=' * 80}")
        
        try:
            # Parse PDF
            resultado = parser.processar_pdf(str(full_path))
            
            # Check for extracted data
            print(f"\n✅ PDF processado com sucesso!")
            print(f"\nArquivo: {resultado.get('nome_arquivo')}")
            print(f"Data extração: {resultado.get('data_extracao')}")
            print(f"Idioma: {resultado.get('idioma')}")
            
            # Count non-empty sections
            secoes_com_dados = 0
            for i in range(1, 16):
                secao_key = f'secao_{i}_' if i < 10 else f'secao_{i}_'
                # Find the actual section key
                for key in resultado.keys():
                    if key.startswith(f'secao_{i}'):
                        if resultado[key]:  # If section has data
                            secoes_com_dados += 1
                        break
            
            print(f"\n📊 Resumo de Extração:")
            print(f"   - Seções com dados extraídos: {secoes_com_dados}/15")
            
            # Show key extractions
            secao_1 = resultado.get('secao_1_identificacao', {})
            if secao_1:
                print(f"\n📋 Seção 1 - Identificação:")
                if secao_1.get('nome_produto'):
                    print(f"   - Produto: {secao_1['nome_produto']}")
                if secao_1.get('fabricante'):
                    print(f"   - Fabricante: {secao_1['fabricante']}")
                if secao_1.get('email_contato'):
                    print(f"   - Email: {secao_1['email_contato']}")
            
            # Show sample of each section
            print(f"\n📄 Amostra de dados por seção:")
            for i in range(1, 16):
                for key in resultado.keys():
                    if key.startswith(f'secao_{i}'):
                        section_data = resultado[key]
                        if section_data:
                            # Count items in section
                            data_count = len([v for v in section_data.values() if v])
                            print(f"   - {key}: {data_count} campos com dados")
                        break
            
            print(f"\n✅ Processamento bem-sucedido para {full_path.name}")
            
        except Exception as e:
            print(f"\n❌ Erro ao processar PDF: {str(e)}")
            import traceback
            traceback.print_exc()
    
    print(f"\n{'=' * 80}")
    print("FIM DO TESTE")
    print(f"{'=' * 80}\n")


if __name__ == "__main__":
    test_pdf_parser()
