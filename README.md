# ReviveAmbiental - Sistema Automatizado de Classificação de Resíduos

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![ABNT NBR 10004:2024](https://img.shields.io/badge/ABNT%20NBR-10004:2024-orange.svg)](https://www.abnt.org.br/)
[![Status](https://img.shields.io/badge/status-development-yellow.svg)](#status)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## 📋 Descrição

**ReviveAmbiental** é um Sistema Automatizado de Classificação de Resíduos que implementa de forma rigorosa os critérios técnicos e científicos da **ABNT NBR 10004:2024** (Resíduos Sólidos - Classificação e Procedimentos) e **ABNT NBR 10004-2:2024** (Caracterização de Periculosidade).

O sistema segue um **fluxo neuro-simbólico de 4 etapas** que combina processamento de linguagem natural (IA) com validações determinísticas baseadas em normas brasileiras, garantindo classificações consistentes, rastreáveis e conformes com a legislação ambiental.

## 🎯 Visão Geral

O sistema automatiza o processo complexo de classificação de resíduos, que envolve:

1. **Análise detalhada da origem e composição** do resíduo
2. **Enquadramento obrigatório** na Lista Brasileira de Resíduos (Anexo A - Parte 2)
3. **Avaliação rigorosa de periculosidade** conforme critérios Classe I
4. **Emissão formal** do Laudo de Classificação de Resíduo (LCR)

Todas as decisões de classificação são baseadas em:
- ✅ Limites químicos estabelecidos pela NBR 10004-2:2024
- ✅ Propriedades de periculosidade normalizadas (inflamabilidade, corrosividade, reatividade, patogenicidade, toxicidade)
- ✅ Avaliação de Poluentes Orgânicos Persistentes (POPs)
- ✅ Cálculo de Fator M para toxicidade crônica

## ✨ Características Principais

### 🔄 Fluxo de 4 Etapas

| Etapa | Descrição | Entrada | Saída |
|-------|-----------|---------|-------|
| **1️⃣ Coleta & Pré-Classificação** | Parser semântico extrai características do resíduo | Descrição textual, origem, matérias-primas, PDFs | Vetor de características estruturado |
| **2️⃣ Enquadramento LGR** | Busca na Lista Brasileira de Resíduos | Características estruturadas | Código LGR (ex: 06 04 03) |
| **3️⃣ Avaliação de Toxicidade** | Validação de limites químicos e POPs | LGR code + Laudos laboratóriais | Classe (I ou II) + Propriedades |
| **4️⃣ Consolidação Final** | Geração do Laudo Formal | Resultados 1-3 | LCR em JSON/PDF |

### 🔬 Propriedades de Periculosidade (Classe I)

O sistema valida automaticamente:
- **Inflamabilidade** → Ponto de fulgor < 60°C
- **Corrosividade** → pH ≤ 2 ou ≥ 12.5
- **Reatividade** → Instabilidade ou geração de gases tóxicos
- **Patogenicidade** → Presença de agentes patogênicos
- **Toxicidade Aguda** → LD50 e critérios GHS
- **Toxicidade Crônica** → Fator M, carcinogenicidade, mutagenicidade
- **Ecotoxicidade** → Efeitos em organismos aquáticos/terrestres

### 📊 Conformidade Normativa

- ✅ ABNT NBR 10004:2024 - Resíduos Sólidos Classificação
- ✅ ABNT NBR 10004-2:2024 - Caracterização de Periculosidade
- ✅ ABNT NBR 10005 - Lixiviação de Resíduos
- ✅ GHS (Globally Harmonized System) - Classificação de substâncias
- ✅ Convenção de Estocolmo - Poluentes Orgânicos Persistentes

## 🛠️ Stack Técnico

| Componente | Especificação |
|-----------|---------------|
| **Linguagem** | Python 3.11+ |
| **Framework API** | FastAPI 0.100+ |
| **Validação de Dados** | Pydantic V2 |
| **Análise de Dados** | Pandas, NumPy |
| **NLP/Semântica** | (TODO: Transformers, spaCy) |
| **Banco de Dados** | (TODO: PostgreSQL/MongoDB) |
| **Containerização** | Docker |
| **Orquestração** | Docker Compose |

## 📦 Instalação

### Pré-requisitos

- Python 3.11 ou superior
- pip ou conda
- (Opcional) Docker & Docker Compose

### Setup Local

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/revive-ambiental.git
cd ReviveAmbiental

# 2. Crie um ambiente virtual
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure variáveis de ambiente
cp .env.example .env
# Edite .env conforme necessário

# 5. Execute a API
uvicorn app.main:app --reload --port 8000
```

A API estará disponível em: **http://localhost:8000**

### Setup com Docker

```bash
# Build da imagem
docker build -t revive-ambiental .

# Execute o container
docker run -p 8000:8000 -v $(pwd)/data:/app/data revive-ambiental

# Ou com Docker Compose
docker-compose up -d
```

## 🚀 Uso Rápido

### Exemplo 1: Classificação Semântica

```bash
curl -X POST "http://localhost:8000/classify/semantic" \
  -H "Content-Type: application/json" \
  -d '{
    "waste_description": "Resíduo oleoso de processo metalúrgico contendo hidrocarbonetos",
    "origin_process": "Laminação de aço com fluido de corte mineral",
    "raw_materials": ["óleo mineral", "ferro", "aço"],
    "lab_results": {
      "pb": 150,
      "cd": 5,
      "pH": 3.2
    },
    "documents": ["laudo_001.pdf"]
  }'
```

**Resposta esperada:**
```json
{
  "lgr_codes": ["06 04 03"],
  "confidence_score": 0.92,
  "uncertainty_flags": [],
  "raw_features": {
    "description": "...",
    "process": "...",
    "materials": [...]
  }
}
```

### Exemplo 2: Cálculo de Toxicidade

```bash
curl -X POST "http://localhost:8000/calculate/toxicity" \
  -H "Content-Type: application/json" \
  -d '{
    "lgr_code": "06 04 03",
    "lab_results": {
      "pb": 150,
      "cd": 5,
      "hg": 0.05
    },
    "properties": {
      "pH": 3.2,
      "flash_point": 55.0
    }
  }'
```

**Resposta esperada:**
```json
{
  "hazard_class": "I",
  "hazard_properties": ["inflamability", "corrosivity", "toxicity_acute"],
  "toxicity_factor_m": 1.85,
  "compliance_flags": [
    {
      "property_name": "flash_point",
      "threshold": 60,
      "measured_value": 55.0,
      "compliant": false,
      "notes": "Flash point limit per NBR 10004:2024"
    }
  ]
}
```

### Exemplo 3: Geração de LCR

```bash
curl -X POST "http://localhost:8000/report/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "classification_id": "550e8400-e29b-41d4-a716-446655440000",
    "include_details": true
  }'
```

## 📡 Endpoints Disponíveis

### 📋 Classificação (Stage 1 & 2)

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `POST` | `/classify/semantic` | Pré-classificação semântica e enquadramento LGR |
| `GET` | `/classify/lgr/{lgr_code}` | Detalhes de um código LGR específico |

### 🧪 Cálculo de Toxicidade (Stage 3)

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `POST` | `/calculate/toxicity` | Cálculo de classe de periculosidade |
| `GET` | `/calculate/toxicity-limits/{lgr_code}` | Limites de concentração por LGR |
| `GET` | `/calculate/pops-list` | Lista de Poluentes Orgânicos Persistentes |

### 📄 Relatórios (Stage 4)

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `POST` | `/report/generate` | Geração do LCR formal |
| `GET` | `/report/export/{lcr_id}/json` | Exportar LCR como JSON |
| `GET` | `/report/export/{lcr_id}/pdf` | Exportar LCR como PDF |

### 🏥 Monitoramento

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `GET` | `/` | Mensagem de boas-vindas |
| `GET` | `/health` | Status de saúde da API |
| `GET` | `/docs` | Documentação interativa (Swagger UI) |
| `GET` | `/redoc` | Documentação alternativa (ReDoc) |

## 📚 Documentação Completa

Para entender a arquitetura detalhada, fluxo neuro-simbólico, modelos de dados e considerações de implementação, veja:

👉 **[ARCHITECTURE.md](ARCHITECTURE.md)**

Para exemplos de uso avançado e casos de teste, consulte:

👉 **[docs/examples/](docs/examples/)**

Para referências das normas técnicas utilizadas:

👉 **[docs/norm/](docs/norm/)**

## 🧪 Testes

```bash
# Execute todos os testes
pytest tests/ -v

# Com cobertura de código
pytest tests/ --cov=app --cov-report=html

# Teste específico
pytest tests/test_toxicity_calculator.py -v
```

## 📁 Estrutura do Projeto

```
ReviveAmbiental/
├── README.md                          # Este arquivo
├── ARCHITECTURE.md                    # Arquitetura detalhada
├── requirements.txt                   # Dependências Python
├── .env.example                       # Variáveis de ambiente exemplo
├── Dockerfile                         # Containerização
├── docker-compose.yml                 # Orquestração multi-container
│
├── data/
│   └── nbr_tables/                    # Tabelas das normas ABNT
│       ├── lista_brasileira.json      # Anexo A - Parte 2
│       ├── pops_list.json             # Poluentes Orgânicos Persistentes
│       ├── hazard_properties.json     # Propriedades Classe I
│       └── toxicity_limits.json       # Limites de concentração
│
├── app/
│   ├── __init__.py
│   ├── main.py                        # FastAPI app
│   ├── core/
│   │   ├── config.py                  # Configuração
│   │   └── constants.py               # Constantes
│   ├── models/
│   │   ├── waste.py                   # Modelos de entrada
│   │   └── classification.py          # Modelos de saída
│   ├── services/
│   │   ├── semantic_parser.py         # Stage 1 & 2
│   │   ├── toxicity_calculator.py     # Stage 3
│   │   └── report_generator.py        # Stage 4
│   └── routes/
│       ├── classify.py                # Endpoints de classificação
│       ├── calculate.py               # Endpoints de cálculo
│       └── report.py                  # Endpoints de relatórios
│
├── tests/
│   ├── test_semantic_parser.py
│   ├── test_toxicity_calculator.py
│   └── test_report_generator.py
│
└── docs/
    ├── examples/                      # Casos de uso
    │   ├── example_class_i.json
    │   └── example_class_ii.json
    └── norm/                          # Referências normativas
        ├── ABNT_NBR_10004_2024.md
        └── GHS_Classification.md
```

## 🤝 Contribuição

Este é um projeto em desenvolvimento ativo. Contribuições são bem-vindas!

1. Fork o repositório
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

Consulte [CONTRIBUTING.md](CONTRIBUTING.md) para diretrizes detalhadas.

## 📖 Referências Normativas

### Normas Técnicas Principais

- **ABNT NBR 10004:2024** - Resíduos Sólidos - Classificação e Procedimentos
- **ABNT NBR 10004-2:2024** - Resíduos Sólidos - Características de Periculosidade
- **ABNT NBR 10005:2022** - Procedimentos para Obtenção de Extrato Lixiviado de Resíduos Sólidos
- **ABNT NBR 10006:2022** - Procedimentos para Obtenção de Extrato Solubilizado de Resíduos Sólidos

### Legislação Ambiental

- Política Nacional de Resíduos Sólidos (Lei 12.305/2010)
- Decreto 10.936/2022 (Regulamenta a Lei 12.305/2010)
- Resolução CONAMA 313/2002 (Inventário Nacional de Resíduos)

### Padrões Internacionais

- **GHS** (Globally Harmonized System of Classification and Labelling)
- **Convenção de Estocolmo** - POPs (Poluentes Orgânicos Persistentes)

## 📝 Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

## ⚠️ Conformidade Legal

> ⚠️ **AVISO IMPORTANTE**: Este sistema foi desenvolvido para automatizar a classificação de resíduos conforme ABNT NBR 10004:2024. Recomenda-se que classificações críticas (especialmente Classe I) sejam validadas por profissional especializado em gestão ambiental antes da emissão de laudos oficiais.

## 📞 Suporte

- 📧 Email: support@reviveambiental.com.br
- 🐛 Issues: [GitHub Issues](https://github.com/seu-usuario/revive-ambiental/issues)
- 💬 Discussões: [GitHub Discussions](https://github.com/seu-usuario/revive-ambiental/discussions)

---

**Desenvolvido com ♻️ para sustentabilidade ambiental.**

*Última atualização: 2026-05-16*
