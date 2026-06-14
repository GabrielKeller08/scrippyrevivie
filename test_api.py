#!/usr/bin/env python3
"""
Script de teste da API FastAPI com a busca semântica melhorada
"""

import requests
import json
import time
import subprocess
import sys
import os
import signal

# Configurações
BASE_URL = "http://localhost:8000"
ENDPOINT = "/search/waste-code"

def test_api():
    """Testa os endpoints da API."""
    
    # Exemplos para testar
    test_cases = [
        {
            "name": "Teste 1: Resíduos oleosos de processo metalúrgico",
            "description": "Resíduos oleosos de processo metalúrgico"
        },
        {
            "name": "Teste 2: Cinzas de combustão de carvão",
            "description": "Cinzas de combustão de carvão"
        },
        {
            "name": "Teste 3: Dessulfuração de petróleo",
            "description": "Resíduos de dessulfuração de petróleo"
        },
        {
            "name": "Teste 4: Resíduo desconhecido (proteção alucinação)",
            "description": "xyzabc pqrstu mysterium unknown"
        }
    ]
    
    print("\n" + "=" * 80)
    print("TESTE DA API - BUSCA SEMÂNTICA")
    print("=" * 80)
    
    for test in test_cases:
        print(f"\n{test['name']}")
        print("-" * 80)
        
        try:
            # Fazer POST
            response = requests.post(
                f"{BASE_URL}{ENDPOINT}",
                json={"description": test['description']},
                timeout=10
            )
            
            # Exibir resultado
            if response.status_code == 200:
                result = response.json()
                
                print(f"✅ Status HTTP: {response.status_code}")
                print(f"   Status Resultado: {result.get('status', 'N/A')}")
                print(f"   Código: {result.get('code', 'N/A')}")
                print(f"   Descrição: {result.get('description', 'N/A')}")
                print(f"   Confiança: {result.get('confidence', 'N/A')}")
                print(f"   Score: {result.get('similarity_score', 'N/A')}")
                
                if result.get('status') != 'sucesso':
                    print(f"   Recomendação: {result.get('recommendation', 'N/A')}")
                    print(f"   Motivo: {result.get('reason', 'N/A')}")
            else:
                print(f"❌ Erro HTTP {response.status_code}")
                print(f"   Resposta: {response.text}")
        
        except requests.exceptions.ConnectionError:
            print(f"❌ Erro: Não conseguiu conectar ao servidor em {BASE_URL}")
            return False
        except Exception as e:
            print(f"❌ Erro: {e}")
            return False
    
    # Testar endpoints adicionais
    print("\n" + "=" * 80)
    print("TESTES ADICIONAIS")
    print("=" * 80)
    
    # GET /examples
    print("\n📚 GET /search/examples")
    print("-" * 80)
    try:
        response = requests.get(f"{BASE_URL}/search/examples", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Total de exemplos: {data.get('total', 'N/A')}")
            for i, ex in enumerate(data.get('examples', [])[:3], 1):
                print(f"   {i}. {ex}")
        else:
            print(f"❌ Erro: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    # GET /stats
    print("\n📊 GET /search/stats")
    print("-" * 80)
    try:
        response = requests.get(f"{BASE_URL}/search/stats", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Total de códigos: {data.get('total_codes', 'N/A')}")
            print(f"   Códigos com POPs: {data.get('pops_concern_count', 'N/A')}")
            print(f"   Status: {data.get('status', 'N/A')}")
        else:
            print(f"❌ Erro: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    # GET /health
    print("\n🏥 GET /search/health")
    print("-" * 80)
    try:
        response = requests.get(f"{BASE_URL}/search/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Status do serviço: {data.get('status', 'N/A')}")
            print(f"   Códigos carregados: {data.get('waste_codes_loaded', 'N/A')}")
            print(f"   Vector store disponível: {data.get('vector_store_available', 'N/A')}")
        else:
            print(f"❌ Erro: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    print("\n" + "=" * 80)
    print("✨ TESTES CONCLUÍDOS!")
    print("=" * 80)
    
    return True


if __name__ == "__main__":
    print("\n🚀 Aguardando servidor FastAPI iniciar na porta 8000...")
    print("   (Se não estiver rodando, execute: python -m uvicorn app.main:app --port 8000)")
    
    # Tentar conectar ao servidor
    max_retries = 10
    for attempt in range(max_retries):
        try:
            response = requests.get(f"{BASE_URL}/docs", timeout=2)
            print(f"✅ Servidor pronto! Iniciando testes...\n")
            test_api()
            break
        except:
            if attempt < max_retries - 1:
                print(f"   Tentativa {attempt + 1}/{max_retries}... (aguardando {2 - attempt}s)")
                time.sleep(1)
            else:
                print(f"❌ Servidor não respondeu após {max_retries} tentativas")
                print(f"   Verifique se está rodando: python -m uvicorn app.main:app --port 8000")
                sys.exit(1)
