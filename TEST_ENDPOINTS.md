# 📋 Guia de Teste - Endpoints Stage 3

## 🚀 Iniciar Servidor FastAPI

```bash
cd c:\Users\Gustavo\Desktop\ReviveAmbiental
python -m uvicorn app.main:app --reload --port 8000
```

Acesse: http://localhost:8000/docs (Swagger)

---

## 🧪 Testes via cURL

### Teste 1: Fator M Alto (> 1.0) → CLASSE I

```bash
curl -X POST "http://localhost:8000/calculate/toxicity" \
  -H "Content-Type: application/json" \
  -d '{
    "components": [
      {
        "name": "Chumbo",
        "cas_number": "7439-92-1",
        "concentration": 2.5,
        "unit": "mg/L"
      },
      {
        "name": "Cádmio",
        "cas_number": "7440-43-9",
        "concentration": 0.8,
        "unit": "mg/L"
      }
    ],
    "pH": 6.5,
    "has_pops": false,
    "lgr_code": "06 04 03"
  }'
```

**Esperado:**
```json
{
  "hazard_class": "Classe I - Perigoso",
  "hazard_properties": ["Toxicidade Crônica - Fator M ≥ 1.0"],
  "toxicity_factor_m": "3.100000",
  "explanation": "Fator M = 3.10 ≥ 1.0..."
}
```

---

### Teste 2: pH Ácido (≤ 2.0) → CLASSE I

```bash
curl -X POST "http://localhost:8000/calculate/toxicity" \
  -H "Content-Type: application/json" \
  -d '{
    "components": [
      {
        "name": "Água",
        "cas_number": "7732-18-5",
        "concentration": 0.1,
        "unit": "mg/L"
      }
    ],
    "pH": 1.5,
    "has_pops": false,
    "lgr_code": "16 06 01"
  }'
```

**Esperado:**
```json
{
  "hazard_class": "Classe I - Perigoso",
  "hazard_properties": ["Corrosividade Ácida (pH ≤ 2.0)"],
  "explanation": "pH = 1.5 ≤ 2.0 (ácido) → CLASSE I"
}
```

---

### Teste 3: POPs Detectado → CLASSE I (prioridade máxima)

```bash
curl -X POST "http://localhost:8000/calculate/toxicity" \
  -H "Content-Type: application/json" \
  -d '{
    "components": [
      {
        "name": "Solo",
        "cas_number": "7732-18-5",
        "concentration": 0.001,
        "unit": "mg/L"
      }
    ],
    "pH": 7.0,
    "has_pops": true,
    "lgr_code": "17 05 03"
  }'
```

**Esperado:**
```json
{
  "hazard_class": "Classe I - Perigoso",
  "hazard_properties": ["Poluentes Orgânicos Persistentes (POPs)"],
  "explanation": "Contém Poluentes Orgânicos Persistentes → CLASSE I"
}
```

---

### Teste 4: Conforme (Classe II)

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

**Esperado:**
```json
{
  "hazard_class": "Classe II - Não Perigoso",
  "hazard_properties": [],
  "toxicity_factor_m": "0.500000",
  "explanation": "Resíduo classificado como CLASSE II - Não Perigoso..."
}
```

---

### Teste 5: Consultar Limite de Concentração

```bash
curl -X GET "http://localhost:8000/calculate/toxicity-limits/7439-92-1"
```

**Esperado:**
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

### Teste 6: Listar POPs

```bash
curl -X GET "http://localhost:8000/calculate/pops-list"
```

**Esperado:**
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

### Teste 7: Listar Todas as Substâncias

```bash
curl -X GET "http://localhost:8000/calculate/substances"
```

**Esperado:**
```json
{
  "total": 10,
  "substances": [
    {
      "cas_number": "7439-92-1",
      "name": "Chumbo",
      "unit": "mg/L"
    }
  ],
  "status": "completo"
}
```

---

## 📊 Verificação Manual no Swagger

1. Abra: http://localhost:8000/docs
2. Clique em "POST /calculate/toxicity"
3. Clique em "Try it out"
4. Cole um dos JSONs acima em "Request body"
5. Clique em "Execute"
6. Verifique o "Response body"

---

## 🔍 Logs de Execução

Os logs do motor estão em padrão console:

```
[calculate_toxicity] LGR: 06 04 03, pH: 6.5, has_pops: False
[calculate_toxicity] Fator M = 3.100000 → CLASSE I
[calculate_toxicity] Classificação final: Classe I - Perigoso
```

---

## ✅ Checklist de Validação

- [ ] Servidor inicia sem erros
- [ ] Swagger carrega em http://localhost:8000/docs
- [ ] POST /toxicity retorna JSON válido
- [ ] Fator M é calculado corretamente (6 casas decimais)
- [ ] Classificação CLASSE I para Fator M ≥ 1.0
- [ ] Classificação CLASSE I para pH ≤ 2.0
- [ ] Classificação CLASSE I para pH ≥ 12.5
- [ ] Classificação CLASSE I para has_pops = true
- [ ] Classificação CLASSE II quando conforme
- [ ] GET /toxicity-limits retorna limites corretos
- [ ] GET /pops-list retorna POPs do JSON
- [ ] GET /substances retorna todas as substâncias
- [ ] Erros retornam HTTP 422 para validação
- [ ] Erros retornam HTTP 404 para CAS não encontrado
- [ ] Logs aparecem no console

---

## 🐍 Teste Python Direto

```python
from app.services.toxicity_calculator import ToxicityCalculator, ToxicityInput, ChemicalComponent
from decimal import Decimal

# Inicializar
calc = ToxicityCalculator()

# Input
input_data = ToxicityInput(
    components=[
        ChemicalComponent(
            name="Chumbo",
            cas_number="7439-92-1",
            concentration=Decimal("2.5"),
            unit="mg/L"
        )
    ],
    pH=Decimal("6.5"),
    has_pops=False,
    lgr_code="06 04 03"
)

# Calcular
result = calc.calculate_toxicity(input_data)

# Resultado
print(f"Classe: {result.hazard_class}")
print(f"Fator M: {result.toxicity_factor_m}")
print(f"Propriedades: {result.hazard_properties}")
```

---

## 📝 Próximos Passos

1. Implementar Stage 2 (Semantic Parser) para detecção de componentes
2. Integrar Stage 1 com extração de LGR
3. Criar interface web para entrada de dados
4. Gerar LCR (Laudo de Classificação) em PDF (Stage 4)
5. Deploy em produção (Docker + Kubernetes)
