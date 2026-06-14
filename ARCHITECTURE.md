# Arquitetura de ReviveAmbiental

## Índice

1. [Visão Geral](#visão-geral)
2. [Fluxo Neuro-Simbólico](#fluxo-neuro-simbólico)
3. [Arquitetura do Sistema](#arquitetura-do-sistema)
4. [Endpoints RESTful](#endpoints-restful)
5. [Estrutura de Dados](#estrutura-de-dados)
6. [Integração com Normas](#integração-com-normas)
7. [Considerações de Implementação](#considerações-de-implementação)
8. [Fluxo de Implantação](#fluxo-de-implantação)

---

## Visão Geral

ReviveAmbiental implementa uma arquitetura **neuro-simbólica híbrida** que combina:

- **Componente Neurosimbólico (IA)**: Processamento de linguagem natural para extrair características semânticas de descrições textuais de resíduos
- **Componente Simbólico (Regras)**: Validação determinística contra limites químicos e propriedades definidas pela norma

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND                                 │
│        (Coleta de dados, PDFs, Laudos de laboratório)       │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
        ┌─────────────────────┐
        │  STAGE 1 & 2        │
        │ Semantic Parser +   │ ◄──── IA/NLP
        │ LGR Matching        │      (Embeddings/NER)
        └────────────┬────────┘
                     │
                     ▼
        ┌─────────────────────┐
        │  STAGE 3            │
        │ Toxicity Calculator │ ◄──── Validação vs NBR 10004-2:2024
        │ (Classe I vs II)    │      (Limites químicos, POPs, Fator M)
        └────────────┬────────┘
                     │
                     ▼
        ┌─────────────────────┐
        │  STAGE 4            │
        │ Report Generator    │ ◄──── Formalização
        │ (LCR Formal)        │      (JSON/PDF)
        └────────────┬────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              LAUDO DE CLASSIFICAÇÃO (LCR)                   │
│         (Documento Formal - JSON/PDF - 1 ano validade)      │
└─────────────────────────────────────────────────────────────┘
```

---

## Fluxo Neuro-Simbólico

### 📊 Estratégia de 4 Etapas

O sistema processa a classificação de resíduos através de 4 etapas sequenciais, cada uma com responsabilidade específica:

### **Etapa 1: Coleta e Pré-Classificação**

**Objetivo**: Extrair e estruturar informações semânticas da descrição textual do resíduo.

**Input**:
- `waste_description`: Texto livre descrevendo o resíduo (ex: "Resíduo oleoso de processo metalúrgico")
- `origin_process`: Processo que gera o resíduo
- `raw_materials`: Lista de matérias-primas envolvidas
- `documents`: Referências a PDFs, laudos, certificados
- `lab_results`: Resultados preliminares de laboratório

**Processamento**:
1. Parser semântico (IA/NLP) analisa a descrição textual
2. Extração de **features**:
   - Natureza do resíduo (oleoso, metálico, tóxico, etc.)
   - Origem industrial (metalurgia, química, têxtil, etc.)
   - Possíveis substâncias perigosas
   - Indicadores de periculosidade (palavras-chave)
3. Cálculo de **confidence scores** para cada característica

**Output**:
```python
{
    "lgr_codes": ["06 04 03", "06 04 04"],  # Candidatos iniciais
    "confidence_score": 0.92,                # Confiança geral
    "uncertainty_flags": [],                 # Avisos/ambiguidades
    "raw_features": {                        # Características extraídas
        "nature": "oleoso",
        "origin": "metalurgia",
        "hazard_indicators": ["inflamável", "tóxico"],
        "substances": ["hidrocarbonetos", "chumbo"]
    }
}
```

**Tecnologias**:
- NLP/Transformers (ex: spaCy, Hugging Face)
- Named Entity Recognition (NER) para identificar substâncias
- Embeddings para similaridade semântica

---

### **Etapa 2: Enquadramento na Lista Brasileira (LGR)**

**Objetivo**: Mapear o resíduo para código(s) da Lista Geral de Resíduos (Anexo A - Parte 2 da NBR 10004:2024).

**Input**:
- Características estruturadas da Etapa 1
- Candidatos de LGR codes

**Processamento**:
1. Busca em `/data/nbr_tables/lista_brasileira.json` pelos códigos candidatos
2. Validação de conformidade com descrição oficial
3. Desambiguação (se múltiplos códigos aplicáveis)
4. Verificação de **POP concern** (presença de Poluentes Orgânicos Persistentes)

**Dados Consultados**:
```json
{
  "code": "06 04 03",
  "description": "Resíduos contendo hidrocarbonetos",
  "origin": "Processos de refino de petróleo, processamento de petróleo e gás",
  "category": "Perigoso",
  "pops_concern": false
}
```

**Output**:
```python
{
    "lgr_code": "06 04 03",           # Código confirmado
    "description": "Resíduos contendo hidrocarbonetos",
    "has_pops": False,                 # Avaliação preliminar de POPs
    "confidence": 0.88
}
```

**Dados em `/data/nbr_tables/`**:
- `lista_brasileira.json`: Todos os ~5000+ códigos LGR brasileiros

---

### **Etapa 3: Avaliação de Toxicidade e Propriedades**

**Objetivo**: Classificar o resíduo como **Classe I (Perigoso)** ou **Classe II (Não Perigoso)** conforme NBR 10004-2:2024.

**Input**:
- LGR code (Etapa 2)
- `lab_results`: Concentrações químicas medidas (mg/L, mg/kg)
  - Metais pesados (Pb, Cd, Hg, Cr, Ni, Ba, As)
  - Orgânicos (fenol, benzeno, etc.)
- `properties`: Propriedades físico-químicas
  - pH
  - Ponto de fulgor
  - Estabilidade
  - Etc.

**Processamento**:

#### 3.1 Verificação de Propriedades Inflamáveis
```
Se flash_point < 60°C → Classe I
```

#### 3.2 Verificação de Propriedades Corrosivas
```
Se pH ≤ 2 OU pH ≥ 12.5 → Classe I
Se taxa corrosão aço > 6.35 mm/year → Classe I
```

#### 3.3 Verificação de Reatividade
```
Se reage violentamente com água → Classe I
Se gera gases/vapores tóxicos → Classe I
```

#### 3.4 Verificação de Patogenicidade
```
Se contém agentes patogênicos (bio-hazard level ≥ 2) → Classe I
```

#### 3.5 Verificação de Toxicidade Aguda
```
Consultar limites GHS por substância
Se qualquer concentração > limite → Classe I
```

#### 3.6 Verificação de Toxicidade Crônica (Fator M)

**Fator M** = Σ(Cᵢ / Lᵢ) onde:
- Cᵢ = Concentração medida da substância i
- Lᵢ = Limite de concentração da substância i (de `toxicity_limits.json`)

```
Se Fator M ≥ 1 → Classe I
```

**Exemplo**:
```
Fator M = (Pb: 150/1) + (Cd: 5/0.5) + (Hg: 0.05/0.1)
        = 150 + 10 + 0.5 = 160.5
        → Classe I (muito acima do threshold)
```

#### 3.7 Verificação de POPs

Consultar `/data/nbr_tables/pops_list.json`:
```
Se contém POPs (PCB, DDT, Lindano, HCB, PBDE) → Classe I
```

**Output**:
```python
{
    "hazard_class": "I",                           # Perigoso ou Não Perigoso
    "hazard_properties": [
        "inflamability",
        "corrosivity",
        "toxicity_acute",
        "toxicity_chronic"
    ],
    "toxicity_factor_m": 160.5,                    # Cálculo crônico
    "compliance_flags": [
        {
            "property": "flash_point",
            "threshold": 60,
            "measured": 55,
            "compliant": False,
            "notes": "Flash point 55°C < 60°C → PERIGOSO"
        },
        {
            "property": "pH",
            "threshold": "2-12.5",
            "measured": 3.2,
            "compliant": False,
            "notes": "pH 3.2 < 2 é falso, mas ácido forte"
        }
    ]
}
```

---

### **Etapa 4: Consolidação Final (LCR)**

**Objetivo**: Emitir o Laudo de Classificação de Resíduo (LCR) formal, documento técnico que consolida todas as etapas anteriores.

**Input**:
- Resultados das Etapas 1-3
- Metadados: cliente, responsável técnico, data, etc.

**Processamento**:
1. Compilação de todas as análises anteriores
2. Geração de documento formal (LCR) em estrutura pré-definida
3. Cálculo de validade (padrão: 1 ano)
4. Numeração/Identificação única (UUID)

**Output (JSON)**:
```python
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "document_type": "Laudo de Classificação de Resíduo (LCR)",
    "norm_reference": "ABNT NBR 10004:2024",
    "classification": {
        "final_class": "I",                    # Classe final
        "lgr_code": "06 04 03",
        "hazard_properties": [
            "inflamability",
            "toxicity_acute",
            "toxicity_chronic"
        ]
    },
    "toxicity_evaluation": {
        "fator_m": 160.5,
        "has_pops": False,
        "substances_above_limit": [
            {"name": "Pb", "measured": 150, "limit": 1}
        ]
    },
    "metadata": {
        "client_id": "cliente_xyz",
        "generated_by": "ReviveAmbiental v0.1.0",
        "generated_at": "2026-05-16T10:30:00Z",
        "responsible": "Engenheiro Ambiental XYZ",
        "valid_until": "2027-05-16T10:30:00Z"
    }
}
```

**Output (PDF)**: Documento formatado para impressão/arquivo.

---

## Arquitetura do Sistema

### 📦 Componentes Principais

```
app/
├── models/           # Esquemas Pydantic (entrada/saída)
├── services/         # Lógica de negócio (4 etapas)
├── routes/           # Endpoints HTTP
├── core/             # Config + constantes
└── main.py           # FastAPI app
```

### 🔗 Fluxo de Dados

```
Request HTTP
    ↓
    ├─→ Validação Pydantic
    ├─→ Router (classify/calculate/report)
    ├─→ Service (semantic_parser/toxicity_calculator/report_generator)
    ├─→ Consulta de dados em /data/nbr_tables/
    ├─→ Lógica de classificação
    └─→ Response JSON (FastAPI serializa automaticamente)
```

### 💾 Gestão de Dados

**Dados Estáticos** (versionados em Git):
```
/data/nbr_tables/
├── lista_brasileira.json       # Anexo A Part 2 (~5000 códigos)
├── pops_list.json              # POPs (Convenção de Estocolmo)
├── hazard_properties.json      # Propriedades Classe I
└── toxicity_limits.json        # Limites químicos por substância
```

**Dados Dinâmicos** (classificações, laudos):
- TODO: PostgreSQL/MongoDB para persistência
- Cada classificação tem UUID único e trilha de auditoria

---

## Endpoints RESTful

### 1️⃣ **POST /classify/semantic** - Stage 1 & 2

**Descrição**: Realiza pré-classificação semântica e enquadramento na LGR.

**Requisição**:
```json
{
  "waste_description": "Resíduo oleoso de processo metalúrgico com hidrocarbonetos",
  "origin_process": "Laminação de aço com fluido de corte mineral",
  "raw_materials": ["óleo mineral", "ferro", "aço"],
  "lab_results": {
    "pb": 150,
    "cd": 5,
    "hg": 0.05
  },
  "documents": ["laudo_001.pdf", "certif_002.pdf"]
}
```

**Resposta (200 OK)**:
```json
{
  "lgr_codes": ["06 04 03"],
  "confidence_score": 0.92,
  "uncertainty_flags": [],
  "raw_features": {
    "description": "Resíduo oleoso de processo metalúrgico com hidrocarbonetos",
    "process": "Laminação de aço com fluido de corte mineral",
    "materials": ["óleo mineral", "ferro", "aço"],
    "extracted_at": "2026-05-16T10:30:00Z"
  }
}
```

**Erros Possíveis**:
- `400 Bad Request`: Dados inválidos
- `422 Unprocessable Entity`: Validação Pydantic falhou

---

### 2️⃣ **GET /classify/lgr/{lgr_code}** - Detalhes LGR

**Descrição**: Retorna detalhes sobre um código LGR específico.

**Exemplo**: `GET /classify/lgr/06%2004%2003` (URL-encoded)

**Resposta (200 OK)**:
```json
{
  "code": "06 04 03",
  "description": "Resíduos contendo hidrocarbonetos",
  "origin": "Processos de refino de petróleo, processamento de petróleo e gás",
  "category": "Perigoso",
  "pops_concern": false,
  "notes": "Resíduos oleosos de processo metalúrgico"
}
```

---

### 3️⃣ **POST /calculate/toxicity** - Stage 3

**Descrição**: Calcula classe de periculosidade (I ou II) conforme NBR 10004-2:2024.

**Requisição**:
```json
{
  "lgr_code": "06 04 03",
  "lab_results": {
    "pb": 150,
    "cd": 5,
    "hg": 0.05,
    "cr": 25,
    "ni": 10,
    "ba": 500,
    "as": 8
  },
  "properties": {
    "pH": 3.2,
    "flash_point": 55.0,
    "stability": "unstable"
  }
}
```

**Resposta (200 OK)**:
```json
{
  "hazard_class": "I",
  "hazard_properties": [
    "inflamability",
    "corrosivity",
    "toxicity_acute",
    "toxicity_chronic"
  ],
  "toxicity_factor_m": 160.5,
  "compliance_flags": [
    {
      "property_name": "flash_point",
      "threshold": 60,
      "measured_value": 55.0,
      "compliant": false,
      "notes": "Flash point limit per NBR 10004:2024"
    },
    {
      "property_name": "pH",
      "threshold": "2-12.5",
      "measured_value": 3.2,
      "compliant": false,
      "notes": "pH < 2 is corrosive"
    }
  ]
}
```

---

### 4️⃣ **GET /calculate/toxicity-limits/{lgr_code}** - Limites por LGR

**Descrição**: Retorna limites de concentração para um LGR específico.

**Exemplo**: `GET /calculate/toxicity-limits/06%2004%2003`

**Resposta (200 OK)**:
```json
{
  "lgr_code": "06 04 03",
  "substance_limits": [
    {
      "substance": "Chumbo (Pb)",
      "unit": "mg/L",
      "hazard_class_i_limit": 1,
      "hazard_class_ii_limit": 5
    },
    {
      "substance": "Cádmio (Cd)",
      "unit": "mg/L",
      "hazard_class_i_limit": 0.5,
      "hazard_class_ii_limit": 5
    }
  ]
}
```

---

### 5️⃣ **GET /calculate/pops-list** - Lista de POPs

**Descrição**: Retorna lista de Poluentes Orgânicos Persistentes.

**Requisição**: `GET /calculate/pops-list`

**Resposta (200 OK)**:
```json
{
  "pops": [
    {
      "id": "PCB",
      "name": "Bifenilos Policlorados",
      "hazard_level": "Extremely High",
      "regulatory_notes": "Eliminação total obrigatória"
    },
    {
      "id": "DDT",
      "name": "Dicloro-Difenil-Tricloroetano",
      "hazard_level": "Extremely High",
      "regulatory_notes": "Banido desde 2000 em muitos países"
    }
  ]
}
```

---

### 6️⃣ **POST /report/generate** - Stage 4

**Descrição**: Gera o Laudo de Classificação de Resíduo (LCR) formal.

**Requisição**:
```json
{
  "classification_id": "550e8400-e29b-41d4-a716-446655440000",
  "include_details": true
}
```

**Resposta (200 OK)**:
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440099",
  "classification_id": "550e8400-e29b-41d4-a716-446655440000",
  "waste_classification": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "hazard_class": "I",
    "lgr_code": "06 04 03"
  },
  "lcr_document": {
    "document_type": "Laudo de Classificação de Resíduo (LCR)",
    "norm_reference": "ABNT NBR 10004:2024",
    "classification": {
      "final_class": "I",
      "lgr_code": "06 04 03",
      "hazard_properties": ["inflamability", "toxicity_acute"]
    }
  },
  "metadata": {
    "generated_by": "ReviveAmbiental v0.1.0",
    "norm_version": "ABNT NBR 10004:2024"
  },
  "final_class": "I",
  "generated_at": "2026-05-16T10:30:00Z",
  "valid_until": "2027-05-16T10:30:00Z",
  "pdf_url": null
}
```

---

### 7️⃣ **GET /report/export/{lcr_id}/json** - Exportar JSON

**Descrição**: Exporta um LCR em formato JSON.

**Requisição**: `GET /report/export/550e8400-e29b-41d4-a716-446655440099/json`

**Resposta**: LCR completo em JSON (mesma estrutura do POST /report/generate)

---

### 8️⃣ **GET /report/export/{lcr_id}/pdf** - Exportar PDF

**Descrição**: Exporta um LCR em formato PDF (TODO).

**Requisição**: `GET /report/export/550e8400-e29b-41d4-a716-446655440099/pdf`

**Resposta**: Download de arquivo PDF

---

### 🏥 **GET /health** - Health Check

**Descrição**: Verifica status da API.

**Requisição**: `GET /health`

**Resposta (200 OK)**:
```json
{
  "status": "ok",
  "version": "0.1.0",
  "timestamp": "2026-05-16T10:30:00Z"
}
```

---

## Estrutura de Dados

### 📥 Modelos de Entrada

#### **WasteInput**
```python
class WasteInput(BaseModel):
    waste_description: str          # Descrição textual do resíduo
    origin_process: str             # Origem do resíduo
    raw_materials: List[str]        # Matérias-primas envolvidas
    lab_results: Dict[str, float]   # Concentrações químicas
    documents: Optional[List[str]]  # Referências a PDFs/laudos
```

#### **Document**
```python
class Document(BaseModel):
    id: str                         # ID único
    filename: str                   # Nome do arquivo
    content_type: str               # MIME type (application/pdf, etc)
    uploaded_at: datetime           # Data de upload
```

---

### 🔄 Modelos Intermediários

#### **PreClassification**
```python
class PreClassification(BaseModel):
    lgr_codes: List[str]           # Códigos LGR candidatos
    confidence_score: float         # Confiança (0-1)
    uncertainty_flags: List[str]    # Avisos/ambiguidades
    raw_features: Dict             # Features extraídas
```

#### **Classification**
```python
class Classification(BaseModel):
    id: UUID                        # ID único da classificação
    pre_classification: PreClassification
    lgr_code: str                   # Código LGR confirmado
    has_pops: bool                  # Contém POPs?
    hazard_properties: List[str]    # Propriedades perigosas
    toxicity_score: Optional[float] # Score de toxicidade
    hazard_class: str               # "I" ou "II"
```

#### **ComplianceFlag**
```python
class ComplianceFlag(BaseModel):
    property_name: str              # Nome da propriedade (pH, flash_point, etc)
    threshold: float                # Limite normativo
    measured_value: float           # Valor medido
    compliant: bool                 # Dentro do limite?
    notes: Optional[str]            # Notas explicativas
```

#### **ToxicityResult**
```python
class ToxicityResult(BaseModel):
    hazard_class: str               # "I" ou "II"
    hazard_properties: List[str]    # Lista de propriedades perigosas
    toxicity_factor_m: Optional[float]  # Fator M (crônico)
    compliance_flags: List[ComplianceFlag]
```

---

### 📤 Modelos de Saída

#### **LCRReport**
```python
class LCRReport(BaseModel):
    id: UUID                        # ID único do LCR
    classification_id: UUID         # Referência à classificação
    waste_classification: Classification
    lcr_document: Dict              # Documento formal
    metadata: Dict                  # Metadados
    final_class: str                # "I" ou "II"
    generated_at: datetime          # Data/hora de geração
    valid_until: datetime           # Data de validade
    pdf_url: Optional[str]          # URL para download PDF
```

---

## Integração com Normas

### 📋 Dados Normalizados

Todos os dados das normas estão em `/data/nbr_tables/`:

#### **1. lista_brasileira.json** (Anexo A - Parte 2)

Contém ~5000+ códigos de resíduos conforme ABNT NBR 10004:2024.

**Estrutura**:
```json
{
  "code": "06 04 03",
  "description": "Resíduos contendo hidrocarbonetos",
  "origin": "Processos de refino de petróleo...",
  "category": "Perigoso",
  "pops_concern": false
}
```

#### **2. pops_list.json** (Convenção de Estocolmo)

Lista de Poluentes Orgânicos Persistentes sujeitos a eliminação/restrição.

**Substâncias incluídas**:
- PCB (Bifenilos Policlorados)
- DDT (Inseticida)
- Lindano (Pesticida)
- HCB (Hexaclorobenzeno)
- PBDE (Éteres Difenil Polibroados)

#### **3. hazard_properties.json** (NBR 10004-2:2024)

Define 7 propriedades de periculosidade (Classe I):

| Propriedade | Critério | Limite |
|-------------|----------|--------|
| **Inflamabilidade** | Flash point | < 60°C |
| **Corrosividade** | pH | ≤2 ou ≥12.5 |
| **Corrosividade** | Taxa corrosão aço | > 6.35 mm/year |
| **Reatividade** | Reação violenta com H₂O | Qualitativa |
| **Reatividade** | Geração de gases tóxicos | Qualitativa |
| **Patogenicidade** | Micro-organismos patogênicos | Bio-hazard ≥2 |
| **Toxicidade Aguda** | LD50 (oral/dérmica) | GHS Cat. 1-3 |
| **Toxicidade Crônica** | Fator M | ≥ 1 |
| **Ecotoxicidade** | Testes em organismos | OECD standards |

#### **4. toxicity_limits.json** (NBR 10004-2:2024)

Limites de concentração para cada substância química.

**Exemplo**:
```json
{
  "substance": "Chumbo (Pb)",
  "unit": "mg/L",
  "hazard_class_i_limit": 1,
  "hazard_class_ii_limit": 5,
  "measurement_method": "ABNT NBR 10005"
}
```

**Inclusos**:
- Metais pesados: Pb, Cd, Hg, Cr, Ni, Ba, As
- Não-metais: F, fenol, benzeno, tolueno, etc.
- Fator M: Fórmula para toxicidade crônica

---

### 🎯 Lógica de Decisão (Determinística)

```
Se qualquer propriedade perigosa detectada → CLASSE I
Senão se Fator M ≥ 1 → CLASSE I
Senão se contém POP → CLASSE I
Senão → CLASSE II
```

**Não há fuzzy scoring ou probabilidades** - todas as decisões Classe I são confirmadas por limites numéricos específicos da norma.

---

## Considerações de Implementação

### 🎬 Processamento de Linguagem Natural

**Componente**: `SemanticParser` (Stage 1)

**Estratégias** (a implementar):

1. **Named Entity Recognition (NER)**
   - Identificar nomes de substâncias químicas
   - Processos industriais
   - Palavras-chave de periculosidade
   - Bibliotecas: spaCy, Hugging Face Transformers

2. **Text Embeddings**
   - Comparar descrição contra casos conhecidos
   - Mapear para códigos LGR via similaridade semântica
   - Modelos: BERT, DistilBERT, BERTweet

3. **Keyword Matching**
   - Fallback determinístico para casos óbvios
   - Dicionário controlado de substâncias

### ⚖️ Validação Contra Normas

**Componente**: `ToxicityCalculator` (Stage 3)

**Implementação**:
- Carrega limites de `toxicity_limits.json`
- Compara valores medidos vs limites normalizados
- Calcula Fator M conforme fórmula NBR
- **Sem aproximações** - cálculos exatos

### 📊 Auditoria e Rastreabilidade

Cada classificação mantém:
- UUID único
- Timestamp de criação/modificação
- Responsável técnico
- Todas as decisões intermediárias (features extraídas, scores, flags)
- Dados brutos que geraram a decisão

**Objetivo**: Permitir revisão e auditoria completa de qualquer LCR.

### 🔌 Extensibilidade

- Novos laudos/propriedades plugáveis em `/data/nbr_tables/`
- Novos tipos de testes químicos suportados adicionando entradas em `toxicity_limits.json`
- Serviços modularizados (semantic_parser, toxicity_calculator, report_generator) independentes

---

## Fluxo de Implantação

### 📋 Roadmap

```
Phase 1: MVP (Atual)
├── [x] Setup FastAPI + estrutura base
├── [x] Modelos Pydantic
├── [x] JSONs normativos em /data/nbr_tables/
├── [x] Esqueleto dos services (TODO placeholders)
└── [ ] Testes unitários básicos

Phase 2: Core Logic (Próximo)
├── [ ] Implementar SemanticParser (Stage 1)
├── [ ] Implementar LGR lookup (Stage 2)
├── [ ] Implementar ToxicityCalculator completo (Stage 3)
├── [ ] Implementar ReportGenerator (Stage 4)
└── [ ] Testes de integração

Phase 3: AI/NLP
├── [ ] Integrar Transformers para NER
├── [ ] Embeddings para similaridade semântica
├── [ ] Fine-tuning em corpus de resíduos
└── [ ] Validação com especialistas

Phase 4: Persistência
├── [ ] PostgreSQL/MongoDB setup
├── [ ] ORM (SQLAlchemy/Beanie)
├── [ ] Migrations
└── [ ] Backup/Recovery

Phase 5: Production
├── [ ] Docker + Docker Compose
├── [ ] CI/CD (GitHub Actions)
├── [ ] Logging + Monitoring
├── [ ] Rate limiting + Auth
├── [ ] API Key management
└── [ ] Deploy (AWS/GCP/Azure)
```

### 🔨 Build Commands

```bash
# Instalar dependências
pip install -r requirements.txt

# Executar testes
pytest tests/ -v --cov=app

# Lint + Type checking
flake8 app/
mypy app/
black app/

# Documentação
pydoc -w app

# Build Docker
docker build -t revive-ambiental .

# Deploy
docker-compose up -d
```

---

## 📚 Referências Técnicas

### Normas Aplicáveis

- [ABNT NBR 10004:2024] - Resíduos Sólidos - Classificação
- [ABNT NBR 10005:2022] - Lixiviação de Resíduos
- [ABNT NBR 10006:2022] - Solubilização de Resíduos
- [GHS] - Globally Harmonized System
- [Convenção de Estocolmo] - POPs

### Bibliotecas Python

- **FastAPI**: Framework web assíncrono
- **Pydantic**: Validação de dados
- **Pandas**: Análise e processamento de dados
- **spaCy/Hugging Face**: NLP e Transformers
- **SQLAlchemy/Beanie**: ORM
- **ReportLab/WeasyPrint**: Geração de PDF

### Tools

- **pytest**: Testes unitários
- **Docker**: Containerização
- **GitHub Actions**: CI/CD

---

**Documento versão 1.0 - 2026-05-16**

*Desenvolvido para garantir conformidade rigorosa com normas ABNT de classificação de resíduos.*
