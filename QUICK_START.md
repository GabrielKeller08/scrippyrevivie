# 🚀 QUICK START - Stage 3 Motor de Toxicidade

## 1️⃣ Instalação de Dependências

```bash
# Navegue até a pasta do projeto
cd c:\Users\Gustavo\Desktop\ReviveAmbiental

# Instale as dependências
pip install fastapi uvicorn pydantic

# Verifique se está tudo ok
python -c "import app.main; print('✅ Aplicação pronta')"
```

---

## 2️⃣ Iniciar Servidor

```bash
# Terminal 1: Inicie o servidor
cd c:\Users\Gustavo\Desktop\ReviveAmbiental
python -m uvicorn app.main:app --reload --port 8000
```

**Você verá:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

---

## 3️⃣ Acessar Interface

**Swagger UI** (Recomendado para testes):
```
http://localhost:8000/docs
```

**ReDoc** (Documentação alternativa):
```
http://localhost:8000/redoc
```

---

## 4️⃣ Fazer Sua Primeira Requisição

### Via Swagger UI (Mais Fácil)

1. Abra http://localhost:8000/docs
2. Clique em **"POST /calculate/toxicity"**
3. Clique em **"Try it out"**
4. Cole o JSON abaixo em "Request body":

```json
{
  "components": [
    {
      "name": "Chumbo",
      "cas_number": "7439-92-1",
      "concentration": 2.5,
      "unit": "mg/L"
    }
  ],
  "pH": 6.5,
  "has_pops": false,
  "lgr_code": "06 04 03"
}
```

5. Clique em **"Execute"**
6. Veja o resultado:

```json
{
  "hazard_class": "Classe I - Perigoso",
  "hazard_properties": [
    "Toxicidade Crônica - Fator M ≥ 1.0"
  ],
  "toxicity_factor_m": "2.500000",
  "compliance_flags": [
    {
      "component": "Chumbo",
      "flag_type": "CONCENTRACAO_ELEVADA",
      "value": "2.5",
      "limit": "1.0",
      "message": "Chumbo: 2.5 mg/L > 1.0 mg/L (Limite Classe I)"
    }
  ],
  "explanation": "Resíduo classificado como Classe I - Perigoso conforme ABNT NBR 10004-2:2024. Fator M = 2.50 ≥ 1.0"
}
```

---

## 5️⃣ Exemplos Práticos

### Exemplo 1: Resíduo Perigoso (POPs)

```bash
curl -X POST "http://localhost:8000/calculate/toxicity" \
  -H "Content-Type: application/json" \
  -d '{
    "components": [
      {
        "name": "Água Contaminada",
        "cas_number": "7732-18-5",
        "concentration": 0.001,
        "unit": "mg/L"
      }
    ],
    "pH": 7.0,
    "has_pops": true,
    "lgr_code": "16 05 02"
  }'
```

**Resultado:**
```json
{
  "hazard_class": "Classe I - Perigoso",
  "hazard_properties": ["Poluentes Orgânicos Persistentes (POPs)"],
  "explanation": "Contém Poluentes Orgânicos Persistentes → CLASSE I"
}
```

---

### Exemplo 2: Resíduo Conforme (Classe II)

```bash
curl -X POST "http://localhost:8000/calculate/toxicity" \
  -H "Content-Type: application/json" \
  -d '{
    "components": [
      {
        "name": "Chumbo",
        "cas_number": "7439-92-1",
        "concentration": 0.5,
        "unit": "mg/L"
      }
    ],
    "pH": 7.0,
    "has_pops": false,
    "lgr_code": "10 01 01"
  }'
```

**Resultado:**
```json
{
  "hazard_class": "Classe II - Não Perigoso",
  "hazard_properties": [],
  "toxicity_factor_m": "0.500000",
  "explanation": "Resíduo classificado como Classe II - Não Perigoso"
}
```

---

### Exemplo 3: Múltiplos Componentes (Fator M)

```bash
curl -X POST "http://localhost:8000/calculate/toxicity" \
  -H "Content-Type: application/json" \
  -d '{
    "components": [
      {
        "name": "Chumbo",
        "cas_number": "7439-92-1",
        "concentration": 0.8,
        "unit": "mg/L"
      },
      {
        "name": "Cádmio",
        "cas_number": "7440-43-9",
        "concentration": 0.3,
        "unit": "mg/L"
      },
      {
        "name": "Mercúrio",
        "cas_number": "7439-97-6",
        "concentration": 0.1,
        "unit": "mg/L"
      }
    ],
    "pH": 6.5,
    "has_pops": false,
    "lgr_code": "06 04 01"
  }'
```

**Resultado (Fator M = 0.8 + 0.6 + 0.5 = 1.9):**
```json
{
  "hazard_class": "Classe I - Perigoso",
  "hazard_properties": [
    "Toxicidade Crônica - Fator M ≥ 1.0"
  ],
  "toxicity_factor_m": "1.900000",
  "compliance_flags": [
    {
      "component": "Chumbo",
      "flag_type": "FATOR_M_CONTRIBUICAO",
      "value": "0.8",
      "message": "Chumbo contribui com 0.8 ao Fator M"
    },
    ...
  ]
}
```

---

## 6️⃣ Consultar Dados de Referência

### Listar Todas as Substâncias

```bash
curl -X GET "http://localhost:8000/calculate/substances"
```

**Resultado:**
```json
{
  "total": 10,
  "substances": [
    {
      "cas_number": "7439-92-1",
      "name": "Chumbo",
      "unit": "mg/L"
    },
    {
      "cas_number": "7440-43-9",
      "name": "Cádmio",
      "unit": "mg/L"
    },
    ...
  ],
  "status": "completo"
}
```

---

### Consultar Limite de Substância Específica

```bash
curl -X GET "http://localhost:8000/calculate/toxicity-limits/7439-92-1"
```

**Resultado:**
```json
{
  "cas_number": "7439-92-1",
  "substance": "Chumbo",
  "hazard_class_i_limit": 1.0,
  "hazard_class_ii_limit": 5.0,
  "unit": "mg/L",
  "notes": "Tóxico para reprodução (H61)",
  "status": "encontrado"
}
```

---

### Listar POPs (Poluentes Orgânicos Persistentes)

```bash
curl -X GET "http://localhost:8000/calculate/pops-list"
```

**Resultado:**
```json
{
  "total": 5,
  "pops": [
    {
      "cas_number": "1336-36-3",
      "name": "Bifenilos Policlorados",
      "hazard_level": "Extremely High"
    },
    {
      "cas_number": "50-29-3",
      "name": "DDT",
      "hazard_level": "Extremely High"
    }
  ],
  "status": "carregado"
}
```

---

## 7️⃣ Executar Testes Automatizados

```bash
# Script Python com 5 testes
python scripts/test_toxicity_calculator.py
```

**Saída esperada:**
```
================================================================================
SUITE DE TESTES - MOTOR DE CÁLCULO TOXICIDADE (STAGE 3)
================================================================================

================================================================================
TESTE 1: Fator M Alto (> 1.0) → CLASSE I
================================================================================

✓ Entrada validada
  Componentes: 2
  pH: 6.5
  POPs: False

✓ Resultado:
  Classificação: Classe I - Perigoso
  Fator M: 3.100000
  Propriedades: ['Toxicidade Crônica - Fator M ≥ 1.0']
  
✅ PASSOU
...

================================================================================
RESUMO DOS TESTES
================================================================================

✅ Passou: 5/5
❌ Falhou: 0/5

🎉 TODOS OS TESTES PASSARAM!
```

---

## 8️⃣ Estrutura de Resposta

Todas as respostas seguem este padrão:

```python
{
  "hazard_class": "Classe I - Perigoso" | "Classe II - Não Perigoso",
  "hazard_properties": List[str],  # ["POPs", "Fator M ≥ 1.0", "pH ácido", ...]
  "toxicity_factor_m": Decimal | null,  # Apenas se há componentes conhecidos
  "compliance_flags": [
    {
      "component": str,  # Nome do componente
      "flag_type": str,  # "CONCENTRACAO_ELEVADA", "POP_DETECTADO", etc
      "value": str,  # Valor medido
      "limit": str,  # Limite normativo
      "message": str  # Descrição em português
    }
  ],
  "explanation": str  # Justificativa completa em português
}
```

---

## 9️⃣ Tratamento de Erros

### Erro 422 - Validação inválida

```bash
curl -X POST "http://localhost:8000/calculate/toxicity" \
  -H "Content-Type: application/json" \
  -d '{
    "components": [
      {
        "name": "Chumbo",
        "cas_number": "7439-92-1",
        "concentration": -5,  # ❌ Inválido! Deve ser > 0
        "unit": "mg/L"
      }
    ],
    "pH": 6.5,
    "has_pops": false,
    "lgr_code": "06 04 03"
  }'
```

**Resposta:**
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "components", 0, "concentration"],
      "msg": "Concentração deve ser positiva (> 0)",
      "input": -5
    }
  ]
}
```

---

### Erro 404 - CAS não encontrado

```bash
curl -X GET "http://localhost:8000/calculate/toxicity-limits/999-99-9"
```

**Resposta:**
```json
{
  "detail": "CAS 999-99-9 não encontrado na tabela"
}
```

---

## 🔟 Dicas Práticas

| Situação | Ação |
|----------|------|
| Testar endpoint rápido | Use Swagger UI |
| Integrar em script Python | Use `from app.services.toxicity_calculator import ToxicityCalculator` |
| Integrar em JavaScript | Use `fetch()` para POST /toxicity |
| Gerar relatório | Salve JSON result e processe |
| Validar dados antes | Use `python scripts/test_toxicity_calculator.py` |
| Ver logs detalhados | Deixe servidor rodando com `--reload` |

---

## 🔗 Links Úteis

- **Swagger UI**: http://localhost:8000/docs
- **Documentação Técnica**: [ARCHITECTURE.md](../ARCHITECTURE.md)
- **Testes Completos**: [TEST_ENDPOINTS.md](../TEST_ENDPOINTS.md)
- **Status Implementação**: [IMPLEMENTATION_STATUS_STAGE3.md](../IMPLEMENTATION_STATUS_STAGE3.md)
- **README Principal**: [README.md](../README.md)

---

## ✅ Checklist - Sua Primeira Execução

- [ ] Dependências instaladas
- [ ] Servidor iniciado (uvicorn rodando)
- [ ] Swagger UI carregou em http://localhost:8000/docs
- [ ] Fez primeira requisição POST /toxicity
- [ ] Recebeu resposta JSON válida
- [ ] Verificou Fator M calculado corretamente
- [ ] Testou GET /substances
- [ ] Testou GET /pops-list
- [ ] Executou scripts de teste (todos passaram ✅)

---

## 📞 Próximas Etapas

1. **Validação** - Confirmar resultados com dados reais
2. **Stage 2** - Implementar parser semântico
3. **Stage 4** - Gerar PDFs com resultados
4. **Database** - Persistência em PostgreSQL
5. **Deployment** - Docker + produção

---

**Status**: ✅ **PRONTO PARA USAR**

O motor está 100% funcional e pronto para classificar resíduos! 🎉
