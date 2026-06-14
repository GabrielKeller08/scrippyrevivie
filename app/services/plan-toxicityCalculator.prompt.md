# Plano de Desenvolvimento - Motor de Cálculo de Toxicidade (Stage 3)

## 🎯 Objetivo
Desenvolver o motor de cálculo Stage 3 do ReviveAmbiental com precisão química usando FastAPI, Pydantic e tipagem rigorosa conforme ABNT NBR 10004-2:2024 Tabela B.2.

---

## 📋 Requisitos Técnicos

### 1. Arquitetura
- **Framework**: FastAPI com Pydantic V2
- **Tipagem**: Strict typing com `Union`, `Optional`, `Decimal`
- **Precisão Numérica**: `Decimal` com 6 casas decimais
- **Arredondamento**: `ROUND_HALF_UP` conforme NBR
- **Encoding**: UTF-8 para português

### 2. Modelos Pydantic

#### `ChemicalComponent`
```
├── name: str (min_length=1)
├── cas_number: str (min_length=5)
├── concentration: Decimal (> 0, 6 casas decimais)
└── unit: str (regex: "mg/L|mg/kg")
```

#### `ToxicityInput`
```
├── components: List[ChemicalComponent] (≥ 0 items)
├── pH: Decimal (0.0 ≤ pH ≤ 14.0)
├── has_pops: bool (default: False)
└── lgr_code: str (min_length=8, formato: "XX XX XX")
```

#### `ComplianceFlag`
```
├── property_name: str
├── threshold: Decimal (6 casas decimais)
├── measured_value: Decimal (6 casas decimais)
├── compliant: bool
└── notes: Optional[str]
```

#### `ToxicityResult`
```
├── hazard_class: str ("Classe I - Perigoso" | "Classe II - Não Perigoso")
├── hazard_properties: List[str]
├── toxicity_factor_m: Optional[Decimal] (Σ Ci/Li)
├── compliance_flags: List[ComplianceFlag]
└── explanation: str (relatório textual em português)
```

### 3. Lógica de Cálculo (NBR 10004-2:2024)

#### Fator M (Toxicidade Crônica)
```
Fator M = Σ(Ci / Li)
  Onde:
    Ci = Concentração da substância i
    Li = Limite de Concentração Classe I da substância i
    
  Critério:
    Se Fator M ≥ 1.0 → CLASSE I (Perigoso)
    Se Fator M < 1.0 → Continua validações
```

#### Corrosividade (pH)
```
Corrosivo se:
  pH ≤ 2.0 (ácida) → CLASSE I
  OU
  pH ≥ 12.5 (básica) → CLASSE I
```

#### POPs (Poluentes Orgânicos Persistentes)
```
Se has_pops = true → CLASSE I automaticamente
```

#### Lógica de Classificação (Prioridade)
```
1. has_pops == true?
   └─ Sim → CLASSE I ✓
   
2. Fator M ≥ 1.0?
   └─ Sim → CLASSE I ✓
   
3. pH ≤ 2.0 OU pH ≥ 12.5?
   └─ Sim → CLASSE I ✓
   
4. Nenhuma acima?
   └─ CLASSE II (Não Perigoso)
```

### 4. Carregamento de Dados

#### JSON: `data/nbr_tables/toxicity_limits.json`
```json
{
  "substance_limits": [
    {
      "cas_number": "7439-92-1",
      "substance": "Chumbo",
      "hazard_class_i_limit": 1.0,
      "hazard_class_ii_limit": 5.0,
      "unit": "mg/L",
      "notes": "..."
    }
  ]
}
```

#### JSON: `data/nbr_tables/pops_list.json`
```json
{
  "pops_substances": [
    {
      "cas_number": "1336-36-3",
      "id": "PCB",
      "name": "Bifenilos Policlorados",
      "hazard_level": "Extremely High"
    }
  ]
}
```

### 5. Tratamento de Erros

| Erro | Ação |
|---|---|
| CAS não encontrado | Log warning, ignorar (não contributui ao Fator M) |
| Concentração negativa | `ValueError` |
| Arquivo JSON ausente | `FileNotFoundError` com path no erro |
| JSON inválido | `json.JSONDecodeError` |
| Divisão por zero (limite=0) | Tratamento especial, saltar |

---

## 🏗️ Classe ToxicityCalculator

### Métodos Públicos

#### `__init__()`
- Carrega `toxicity_limits.json`
- Carrega `pops_list.json`
- Indexa dados por CAS number
- Loga informações de inicialização

#### `calculate_toxicity(input: ToxicityInput) -> ToxicityResult`
- **Método principal**
- Executa pipeline completo
- Retorna resultado estruturado

### Métodos Privados

#### `_load_toxicity_limits() -> None`
- Path: `data/nbr_tables/toxicity_limits.json`
- Cria índice: `{CAS: {substance, limits, unit}}`
- Converte valores para `Decimal`

#### `_load_pops_list() -> None`
- Path: `data/nbr_tables/pops_list.json`
- Cria índice: `{CAS: {name, hazard_level}}`

#### `_calculate_factor_m(components: List[ChemicalComponent]) -> Optional[Decimal]`
- Loop através de componentes
- Procura CAS em `toxicity_limits`
- Calcula Ci/Li para cada componente
- Soma ratios: Σ(Ci/Li)
- Arredonda para 6 casas decimais
- Retorna `Decimal` ou `None`

#### `_check_corrosivity(pH: Decimal) -> bool`
- Retorna `True` se pH ≤ 2.0 ou pH ≥ 12.5
- Retorna `False` caso contrário

---

## 📊 Fluxo de Processamento

```
Input: ToxicityInput
    ↓
[1] Validar entrada (Pydantic)
    ↓
[2] Verificar POPs
    ├─ has_pops = true?
    └─ Sim → CLASSE I + flag + encerrar
    ↓
[3] Calcular Fator M
    ├─ Loop componentes
    ├─ Procurar CAS em tabela
    ├─ Σ(Ci/Li)
    └─ Fator M ≥ 1.0?
       └─ Sim → CLASSE I + flag + continuar
    ↓
[4] Validar pH
    ├─ pH ≤ 2.0 ou ≥ 12.5?
    └─ Sim → CLASSE I + flag
    ↓
[5] Montar resultado
    ├─ hazard_class
    ├── hazard_properties[]
    ├── toxicity_factor_m
    ├── compliance_flags[]
    └── explanation (português)
    ↓
Output: ToxicityResult
```

---

## 💻 Implementação

### Dependências
```
pydantic>=2.0
python-decimal (built-in)
logging (built-in)
json (built-in)
pathlib (built-in)
```

### Arquivo: `app/services/toxicity_calculator.py`

**Estrutura:**
1. Imports (logging, decimal, typing, json, pathlib, pydantic)
2. Constantes NBR (classes, limites, threshold)
3. Modelos Pydantic (4 modelos)
4. Classe ToxicityCalculator (1 classe, 6 métodos)
5. Exemplos de uso (docstring)

**Tamanho esperado:** 400+ linhas

### Validadores Pydantic

```python
@validator('concentration', pre=True)
def validate_concentration(cls, v):
    # Converter para Decimal
    # Validar positivo
    # Arredondar 6 casas
    
@validator('pH', pre=True)
def validate_pH(cls, v):
    # Converter para Decimal
    # Validar range 0-14
    
@validator('threshold', 'measured_value', pre=True)
def convert_to_decimal(cls, v):
    # Converter para Decimal
    # Arredondar 6 casas
```

---

## 🧪 Testes Esperados

### Teste 1: Fator M Alto
```
Input:
  Pb: 2.5 mg/L (limite: 1.0)
  Cd: 0.8 mg/L (limite: 0.5)
  
Esperado:
  Fator M = 2.5/1.0 + 0.8/0.5 = 2.5 + 1.6 = 4.1
  CLASSE I ✓
```

### Teste 2: pH Ácido
```
Input:
  pH: 1.5
  
Esperado:
  pH ≤ 2.0 → CLASSE I ✓
```

### Teste 3: POPs Detectado
```
Input:
  has_pops: true
  
Esperado:
  CLASSE I ✓ (independente de outros fatores)
```

### Teste 4: Conforme (Classe II)
```
Input:
  Pb: 0.5 mg/L (limite: 1.0)
  pH: 7.0
  has_pops: false
  
Esperado:
  Fator M = 0.5 < 1.0
  pH conforme (2.0-12.5)
  Sem POPs
  CLASSE II ✓
```

### Teste 5: CAS Desconhecido
```
Input:
  Substância X com CAS inválido
  
Esperado:
  Log warning
  Ignorado no Fator M
  Sem erro ✓
```

---

## 📈 Métricas de Sucesso

- [ ] Todas as 4 classes Pydantic definidas com validadores
- [ ] Método `_calculate_factor_m()` retorna Decimal com 6 casas
- [ ] Classificação Classe I/II conforme lógica de prioridade
- [ ] JSONs carregados e indexados por CAS
- [ ] Mensagens de erro claras em português
- [ ] Relatório textual explicativo em `explanation`
- [ ] Arquivo pronto para importação em `app/routes/calculate.py`
- [ ] 400+ linhas com docstrings completas

---

## 🔗 Integração com Rotas

```python
# app/routes/calculate.py

from fastapi import APIRouter
from app.services.toxicity_calculator import ToxicityCalculator, ToxicityInput

router = APIRouter(prefix="/calculate", tags=["toxicity"])
calculator = ToxicityCalculator()

@router.post("/toxicity")
async def calculate_toxicity(input_data: ToxicityInput):
    result = calculator.calculate_toxicity(input_data)
    return result
```

---

## ✅ Checklist de Conclusão

- [ ] Arquivo `app/services/toxicity_calculator.py` criado
- [ ] Constantes NBR definidas (PH_ACIDIC_LIMIT, FATOR_M_THRESHOLD, etc)
- [ ] 4 modelos Pydantic com validadores
- [ ] ToxicityCalculator.__init__() implementado
- [ ] ToxicityCalculator.calculate_toxicity() implementado
- [ ] ToxicityCalculator._calculate_factor_m() implementado
- [ ] ToxicityCalculator._check_corrosivity() implementado
- [ ] _load_toxicity_limits() lê JSON e indexa por CAS
- [ ] _load_pops_list() lê JSON e indexa por CAS
- [ ] Tratamento robusto de erros (FileNotFoundError, JSONDecodeError)
- [ ] Logging com logger.info/warning/debug
- [ ] Docstrings em português para todas as classes e métodos
- [ ] Arredondamento com ROUND_HALF_UP e 6 casas decimais
- [ ] Arquivo sem erros de sintaxe Python
- [ ] Pronto para importação: `from app.services.toxicity_calculator import ToxicityCalculator`

---

## 📝 Próximos Passos

1. **Criar arquivo** `app/services/toxicity_calculator.py` com implementação completa
2. **Testar** com dados do PDF extraído
3. **Integrar** com `app/routes/calculate.py`
4. **Documentar** endpoints em Swagger/ReDoc
5. **Implementar** Stage 2 (Semantic Parser)
6. **Criar** pytest suite completa

---

## 📚 Referências

- ABNT NBR 10004-2:2024 - Tabela B.2 (Limites de Concentração)
- Convenção de Estocolmo - POPs
- GHS - Globally Harmonized System (Códigos H)
- Pydantic V2 Documentation
- Python Decimal Module Documentation
