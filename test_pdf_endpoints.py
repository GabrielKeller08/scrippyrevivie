"""
Test the new PDF Parser API endpoints
Tests both /parse-fds and /parse-fds-with-search endpoints
"""

import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"

# Test PDF files
TEST_PDFS = [
    "docs/examples/FDSR BORRACHA.pdf",
    "docs/examples/0-FDS_Acido-Sulfurico.pdf",
]


def test_pdf_endpoints():
    """Test PDF parser API endpoints."""
    
    print("\n" + "=" * 80)
    print("TESTE DOS ENDPOINTS DE PARSER DE FDS")
    print("=" * 80)
    
    # Wait for server
    max_attempts = 10
    for attempt in range(max_attempts):
        try:
            response = requests.get(f"{BASE_URL}/parse-fds/health", timeout=2)
            if response.status_code == 200:
                print(f"\n✅ Servidor disponível em {BASE_URL}")
                break
        except requests.exceptions.ConnectionError:
            if attempt < max_attempts - 1:
                print(f"⏳ Aguardando servidor... ({attempt + 1}/{max_attempts})")
                time.sleep(1)
            else:
                print(f"\n❌ Servidor não respondeu em {BASE_URL}")
                return
    
    # Test health endpoint
    print(f"\n{'=' * 80}")
    print("TEST 1: Health Check")
    print(f"{'=' * 80}")
    try:
        response = requests.get(f"{BASE_URL}/parse-fds/health")
        print(f"✅ Status: {response.status_code}")
        data = response.json()
        print(f"   Serviço: {data.get('service')}")
        print(f"   Versão: {data.get('version')}")
        print(f"   Status: {data.get('status')}")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    # Test /parse endpoint
    print(f"\n{'=' * 80}")
    print("TEST 2: POST /parse-fds/parse - Parse FDS PDF")
    print(f"{'=' * 80}")
    
    for pdf_path in TEST_PDFS:
        full_path = Path(pdf_path)
        if not full_path.exists():
            print(f"\n❌ Arquivo não encontrado: {pdf_path}")
            continue
        
        print(f"\n📄 Testando: {full_path.name}")
        try:
            with open(full_path, "rb") as f:
                files = {"file": f}
                response = requests.post(
                    f"{BASE_URL}/parse-fds/parse",
                    files=files,
                    timeout=30
                )
            
            if response.status_code == 200:
                print(f"   ✅ HTTP Status: {response.status_code}")
                data = response.json()
                
                print(f"   📊 Dados extraídos:")
                print(f"      - Arquivo: {data.get('nome_arquivo')}")
                print(f"      - Data: {data.get('data_extracao')}")
                print(f"      - Idioma: {data.get('idioma')}")
                
                # Count sections with data
                secoes_com_dados = sum(1 for k, v in data.items() if k.startswith('secao_') and v)
                print(f"      - Seções com dados: {secoes_com_dados}/15")
                
                # Show sample from Section 1
                sec1 = data.get('secao_1_identificacao', {})
                if sec1 and sec1.get('nome_produto'):
                    print(f"      - Produto (Seção 1): {sec1['nome_produto']}")
                
            else:
                print(f"   ❌ HTTP Status: {response.status_code}")
                print(f"   Erro: {response.json()}")
        except Exception as e:
            print(f"   ❌ Erro: {e}")
    
    # Test /parse-with-search endpoint
    print(f"\n{'=' * 80}")
    print("TEST 3: POST /parse-fds/parse-with-search - Parse + Classify")
    print(f"{'=' * 80}")
    
    for pdf_path in TEST_PDFS:
        full_path = Path(pdf_path)
        if not full_path.exists():
            continue
        
        print(f"\n📄 Testando: {full_path.name}")
        try:
            with open(full_path, "rb") as f:
                files = {"file": f}
                response = requests.post(
                    f"{BASE_URL}/parse-fds/parse-with-search",
                    files=files,
                    timeout=30
                )
            
            if response.status_code == 200:
                print(f"   ✅ HTTP Status: {response.status_code}")
                data = response.json()
                
                fds_data = data.get('fds_data', {})
                classification = data.get('waste_classification')
                
                print(f"   📋 FDS Data:")
                print(f"      - Arquivo: {fds_data.get('nome_arquivo')}")
                
                sec1 = fds_data.get('secao_1_identificacao', {})
                if sec1 and sec1.get('nome_produto'):
                    print(f"      - Produto: {sec1['nome_produto']}")
                
                if classification:
                    print(f"   🔍 Classificação de Resíduo:")
                    print(f"      - Status: {classification.get('status')}")
                    print(f"      - Código: {classification.get('code')}")
                    print(f"      - Descrição: {classification.get('description')}")
                    print(f"      - Confiança: {classification.get('confidence')}")
                else:
                    print(f"   ℹ️  Nenhuma classificação disponível")
            else:
                print(f"   ❌ HTTP Status: {response.status_code}")
                print(f"   Erro: {response.json()}")
        except Exception as e:
            print(f"   ❌ Erro: {e}")
    
    print(f"\n{'=' * 80}")
    print("✨ TESTES CONCLUÍDOS")
    print(f"{'=' * 80}\n")


if __name__ == "__main__":
    test_pdf_endpoints()
