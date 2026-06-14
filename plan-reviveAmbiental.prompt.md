# Plan: Geração de README.md e ARCHITECTURE.md

## TL;DR
Criar dois documentos de referência que estabeleçam a identidade do projeto e a arquitetura técnica. README.md apresentará o projeto, objetivos e setup inicial. ARCHITECTURE.md detalharão o fluxo neuro-simbólico, endpoints FastAPI e integração com normas ABNT.

## Estrutura de Pastas (Prerequisito)
```
ReviveAmbiental/
├── README.md
├── ARCHITECTURE.md
├── data/
│   └── nbr_tables/  (JSON com tabelas da NBR 10004-2:2024)
├── app/
│   ├── __init__.py
│   ├── main.py  (FastAPI app)
│   ├── core/
│   │   ├── config.py
│   │   └── constants.py
│   ├── models/
│   │   ├── waste.py
│   │   └── classification.py
│   ├── services/
│   │   ├── semantic_parser.py
│   │   ├── toxicity_calculator.py
│   │   └── report_generator.py
│   └── routes/
│       ├── classify.py
│       ├── calculate.py
│       └── report.py
└── docs/
    ├── examples/
    └── norm/
```

## Conteúdo do README.md

### Seções Obrigatórias:
1. **Título e Descrição**: "Sistema Automatizado de Classificação de Resíduos ABNT NBR 10004:2024"
2. **Badges**: Python version, FastAPI, Status
3. **Visão Geral**: O que o sistema faz, conformidade com normas
4. **Características Principais**: 
   - Fluxo de 4 etapas
   - Integração com NBR 10004-1 e 10004-2
   - Análise de POPs e propriedades Classe I
   - Geração de LCR
5. **Stack Técnico**: Python 3.11+, FastAPI, Pydantic, Pandas
6. **Instalação**: pip install -r requirements.txt, setup.py instruções
7. **Uso Rápido**: Exemplo básico de chamada ao endpoint
8. **Endpoints Disponíveis**: Tabela com /classify/semantic, /calculate/toxicity, /report/generate
9. **Contribuição**: Referência a ARCHITECTURE.md para setup completo
10. **Licença e Conformidade**: ABNT NBR 10004:2024

## Conteúdo do ARCHITECTURE.md

### 1. Visão Arquitetural
- Diagrama conceitual (ASCII ou referência): Frontend (coleta dados) → API (lógica) → LCR (saída)
- Princípios de design: Separação neuro-simbólica

### 2. Fluxo Neuro-Simbólico (Core)
Detalhar as 4 etapas:

**Etapa 1: Coleta e Pré-Classificação**
- Input: Dados de cliente, descrição textual do resíduo, documentos PDF
- Processamento: Parser semântico (IA) extrai características
- Output: Vetor de características estruturado

**Etapa 2: Enquadramento na LGR**
- Input: Vetor de características
- Processamento: Busca em /data/nbr_tables/lista_brasileira.json (Anexo A Part 2)
- Output: Código de resíduo (ex: 06 04 03) ou "não listado"

**Etapa 3: Avaliação de Toxicidade e Propriedades**
- Input: Resultado da LGR + Laudos laboratóriais
- Processamento:
  - Verificação POPs (lista específica)
  - Cálculo de Fator M (toxicidade crônica)
  - Validação de limites químicos vs NBR 10004-2:2024
- Output: Classe (I ou II), propriedades perigosas

**Etapa 4: Consolidação Final**
- Input: Resultados das 3 etapas anteriores
- Processamento: Geração de LCR (Laudo de Classificação de Resíduo)
- Output: Documento formal em JSON/PDF

### 3. Endpoints RESTful (FastAPI)

#### POST /classify/semantic
```
Input:
  - waste_description: string (descrição textual)
  - source_code: string (código origem)
  - document_ids: list[string] (referências aos PDFs)
  
Output:
  - pre_classification: dict
  - confidence_score: float
  - lgr_codes: list[string]
  - uncertainty_flags: list[string]
```

#### POST /calculate/toxicity
```
Input:
  - lgr_code: string
  - lab_results: dict (concentrações químicas)
  - properties: dict (pH, ponto de fulgor, etc)
  
Output:
  - hazard_class: string ("I" ou "II")
  - hazard_properties: list[string]
  - toxicity_factor_m: float (se aplicável)
  - compliance_flags: list[dict]
```

#### POST /report/generate
```
Input:
  - classification_id: string (UUID da classificação)
  - include_details: bool
  
Output:
  - lcr_document: dict (estrutura LCR formal)
  - generated_at: datetime
  - valid_until: datetime
  - pdf_url: string (se gerado)
```

### 4. Estrutura de Dados Centrais

**WasteInput** (Entrada):
- waste_description: str
- origin_process: str
- raw_materials: list[str]
- lab_results: dict[str, float]
- documents: list[Document]

**Classification** (Intermediário):
- pre_classification: dict
- lgr_code: str
- has_pops: bool
- hazard_properties: list[str]
- toxicity_score: float

**LCRReport** (Saída):
- id: UUID
- waste_classification: Classification
- metadata: dict (data, responsável, normas)
- final_class: str ("I" ou "II")
- validity: timedelta

### 5. Integração com Normas

**/data/nbr_tables/** contém:
- `lista_brasileira.json`: Anexo A Part 2 (códigos e descrições)
- `pops_list.json`: Poluentes Orgânicos Persistentes (Anexo específico)
- `hazard_properties.json`: Propriedades Classe I (inflamabilidade, corrosividade, etc)
- `toxicity_limits.json`: Limites químicos NBR 10004-2:2024 (por substância)

### 6. Considerações de Implementação

- **IA/NLP**: Parser semântico usa embeddings ou NER para extrair propriedades de texto livre
- **Validação**: Todas as decisões Classe I são baseadas em limites hardcoded da norma (não há "scores" fuzzy)
- **Auditoria**: Cada classificação mantém trilha de decisões (rastreabilidade)
- **Extensibilidade**: Novos laudos/propriedades podem ser plugados sem modificar lógica core

### 7. Fluxo de Implantação

1. Setup FastAPI e dependências
2. População de `/data/nbr_tables/` com JSON das normas
3. Implementação do semantic parser (etapa 1)
4. Implementação do LGR lookup (etapa 2)
5. Implementação do toxicity calculator (etapa 3)
6. Implementação do report generator (etapa 4)
7. Testes unitários e integração
8. Deploy

## Verificação
- [ ] README.md renderiza bem (markdown válido)
- [ ] ARCHITECTURE.md contém todos endpoints e fluxo descrito
- [ ] Estrutura de pastas criada conforme especificado
- [ ] Exemplo de JSON em /data/ pronto para referência
