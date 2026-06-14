# 🗺️ ROADMAP - ReviveAmbiental (2025)

## 📍 Status Atual
✅ **Stage 3: Motor de Toxicidade - COMPLETO**

---

## 📅 Fases de Desenvolvimento

### Phase 1: Validação & Testes (Semana 1)
**Status**: 🟡 Pronto para iniciar

**Tarefas:**
- [ ] Executar script de testes automatizados
- [ ] Testar 10+ casos reais com dados de clientes
- [ ] Validar cálculos de Fator M manualmente
- [ ] Testar endpoints via Swagger UI
- [ ] Verificar logs detalhados
- [ ] Documentar edge cases

**Saídas:**
- Relatório de validação
- Lista de edge cases
- Dados de teste (json)

---

### Phase 2: Stage 2 - Semantic Parser (Semanas 2-3)
**Status**: 🔴 Não iniciado (~10% pronto)

**Objetivo**: Extrair componentes químicos de descrição de resíduo

**Componentes:**
```python
# Input: Descrição em texto
"Solo contaminado com chumbo e cádmio de obra civil"

# Output: Lista de componentes
[
  {"name": "Chumbo", "cas_number": "7439-92-1", "confidence": 0.95},
  {"name": "Cádmio", "cas_number": "7440-43-9", "confidence": 0.92}
]
```

**Implementação:**
1. Setup spaCy ou Transformers
2. Treinar com dataset de descrições
3. Integrar com Stage 3
4. Validar accuracy
5. Criar endpoint: `POST /parse/components`

**Libs Sugeridas:**
- `spacy` - NLP rápido
- `sentence-transformers` - Embeddings
- `fuzzy-string-matching` - Tolerância a typos

---

### Phase 3: Stage 4 - Report Generator (Semanas 3-4)
**Status**: 🟡 Parcialmente pronto (~40%)

**Objetivo**: Gerar Laudo de Classificação de Resíduo (LCR) em PDF

**Estrutura do Laudo:**
```
┌─────────────────────────────────────┐
│ LAUDO DE CLASSIFICAÇÃO DE RESÍDUO   │
├─────────────────────────────────────┤
│ Data: 2025-01-14                    │
│ LGR: 06 04 03                       │
│ Classificação: CLASSE I - PERIGOSO  │
├─────────────────────────────────────┤
│ Componentes:                        │
│  - Chumbo: 2.5 mg/L > 1.0 (Limite) │
│  - Cádmio: 0.8 mg/L > 0.5 (Limite) │
├─────────────────────────────────────┤
│ Fator M: 3.10 ≥ 1.0 → CLASSE I    │
├─────────────────────────────────────┤
│ Validade: 1 ano (até 2026-01-14)   │
│ Assinatura: [_______________]      │
└─────────────────────────────────────┘
```

**Implementação:**
1. Instalar `weasyprint` ou `reportlab`
2. Criar template HTML/CSS
3. Integrar dados do Stage 3
4. Gerar PDF com timestamp
5. Assinatura digital (opcional)
6. Criar endpoint: `POST /report/generate`

**Libs Sugeridas:**
- `weasyprint` - PDF from HTML (melhor)
- `reportlab` - PDF direto (mais rápido)
- `qrcode` - Código QR para rastreamento

---

### Phase 4: Database & Persistence (Semanas 4-5)
**Status**: 🔴 Não iniciado

**Objetivo**: Armazenar classificações para auditoria

**Schema:**
```sql
-- Tabela de Classificações
CREATE TABLE waste_classifications (
  id UUID PRIMARY KEY,
  lgr_code VARCHAR(10),
  description TEXT,
  hazard_class VARCHAR(30),
  toxicity_factor_m DECIMAL(10,6),
  components JSONB,
  created_at TIMESTAMP,
  valid_until TIMESTAMP,
  pdf_url VARCHAR(255)
);

-- Índices
CREATE INDEX idx_lgr_code ON waste_classifications(lgr_code);
CREATE INDEX idx_hazard_class ON waste_classifications(hazard_class);
```

**Setup:**
1. PostgreSQL local ou cloud
2. Alembic para migrations
3. SQLAlchemy ORM
4. CRUD endpoints
5. Auditoria com timestamps

---

### Phase 5: Authentication & Authorization (Semana 5-6)
**Status**: 🔴 Não iniciado

**Objetivo**: Segurança e rastreamento de usuários

**Implementação:**
1. JWT tokens
2. User roles (Admin, Analyst, Viewer)
3. Rate limiting
4. Audit logs
5. CORS configuration

**Endpoints:**
- `POST /auth/login`
- `POST /auth/register`
- `POST /auth/refresh`
- `GET /auth/profile`

---

### Phase 6: Testing & CI/CD (Semana 6-7)
**Status**: 🟡 Partially ready (~20%)

**Objetivo**: Qualidade e automação

**Testes:**
- Unit tests (pytest) - Stage 1, 2, 3, 4
- Integration tests - API endpoints
- E2E tests - Fluxo completo (resíduo → PDF)
- Load tests - 1000 req/s

**CI/CD Pipeline:**
1. GitHub Actions
2. Testes automáticos em cada push
3. Deploy staging em cada PR
4. Deploy production em releases

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - run: pip install -r requirements.txt
      - run: pytest --cov=app
      - run: pylint app/
```

---

### Phase 7: Docker & Deployment (Semana 7-8)
**Status**: 🔴 Não iniciado

**Objetivo**: Containerização e deploy

**Arquivos:**
```dockerfile
# Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]
```

```yaml
# docker-compose.yml
services:
  api:
    build: .
    ports: ["8000:8000"]
    environment:
      DATABASE_URL: postgresql://user:pass@db:5432/revive
    depends_on:
      - db
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: revive
      POSTGRES_PASSWORD: secure_pass
```

**Deploy:**
- [ ] Docker Hub registry
- [ ] AWS ECS ou Heroku
- [ ] Domain + SSL
- [ ] Monitoring (Sentry, DataDog)

---

## 📊 Timeline Visual

```
Semana 1  │ ✅ Phase 1: Validação
Semana 2  │ 🔄 Phase 2: Semantic Parser (inicio)
Semana 3  │ 🔄 Phase 2 + 🔄 Phase 3: Report (inicio)
Semana 4  │ ✅ Phase 2 + ✅ Phase 3 + 🔄 Phase 4: Database
Semana 5  │ 🔄 Phase 4 + 🔄 Phase 5: Auth
Semana 6  │ ✅ Phase 5 + 🔄 Phase 6: Tests
Semana 7  │ 🔄 Phase 6 + 🔄 Phase 7: Docker
Semana 8  │ ✅ Phase 7: Production Ready ✨
```

---

## 🎯 Milestones Principais

| Milestone | Target | Status |
|-----------|--------|--------|
| Stage 3 Operacional | ✅ Completo | ✅ |
| Validação com dados reais | Semana 1 | 🔴 |
| Stage 2 (Semantic) | Semana 3 | 🔴 |
| Stage 4 (Report PDF) | Semana 4 | 🔴 |
| Database PostgreSQL | Semana 5 | 🔴 |
| Production Ready | Semana 8 | 🔴 |

---

## 📦 Dependências por Fase

**Phase 1**: Apenas código existente
```bash
pip install fastapi uvicorn pydantic
```

**Phase 2**: NLP
```bash
pip install spacy sentence-transformers fuzzywuzzy
python -m spacy download pt_core_news_sm
```

**Phase 3**: PDF
```bash
pip install weasyprint  # ou reportlab
```

**Phase 4**: Database
```bash
pip install sqlalchemy alembic psycopg2-binary
```

**Phase 5**: Auth
```bash
pip install python-jose pyjwt python-multipart
```

**Phase 6**: Testing
```bash
pip install pytest pytest-cov pytest-asyncio httpx
```

**Phase 7**: Docker
```bash
# Instale Docker Desktop
```

---

## 🔄 Fluxo Completo (Após todas as phases)

```
1. Usuário entra com:
   ├─ Descrição: "Solo contaminado com Pb e Cd"
   ├─ pH: 6.5
   └─ LGR: 06 04 03

2. Stage 1 & 2 (NLP):
   ├─ Extrai: [Chumbo 7439-92-1, Cádmio 7440-43-9]
   └─ Confidence: 95%, 92%

3. Stage 3 (Motor):
   ├─ Calcula: Fator M = 3.10
   ├─ Classifica: CLASSE I - PERIGOSO
   └─ Flags: [CONCENTRAÇÃO_ELEVADA]

4. Stage 4 (Report):
   ├─ Gera PDF com todos os dados
   ├─ Insere timestamp (válido 1 ano)
   └─ Prepara para download

5. Database:
   ├─ Armazena classificação
   ├─ Cria audit trail
   └─ Permite buscas posteriores

6. Output para usuário:
   ├─ JSON com resultado
   ├─ PDF do laudo
   └─ ID para rastreamento
```

---

## 💡 Oportunidades Futuras

**Médio Prazo (3-6 meses):**
- Mobile app (React Native)
- Integração com laboratórios
- Blockchain para auditoria imutável
- Relatórios estatísticos (dashboard)

**Longo Prazo (6-12 meses):**
- ML para detecção automática (câmera)
- Integração com órgãos reguladores (IBAMA)
- API pública (SaaS)
- Certificação ISO 14001

---

## 🎓 Referências & Normas

- ABNT NBR 10004:2004 - Classificação de resíduos
- ABNT NBR 10004-2:2024 - Detalhes dos testes
- Convenção de Estocolmo - POPs
- CONAMA 313 - Inventário de resíduos
- ISO 14001 - Gestão ambiental

---

## ✅ Checklist - Começar Phase 1

- [ ] Revisar QUICK_START.md
- [ ] Iniciar servidor: `uvicorn app.main:app --reload`
- [ ] Testar endpoints no Swagger
- [ ] Executar `pytest scripts/test_toxicity_calculator.py`
- [ ] Documentar resultados
- [ ] Validar com 5+ casos reais
- [ ] Aprovação para Phase 2

---

**Última Atualização**: 2025-01-14  
**Status Geral**: 🟡 On Track (Stage 3 Completo, Phase 1 Pronto)  
**Próximo Review**: Semana 1 (após validação completa)

---

## 📞 Responsabilidades

| Person | Role | Phase |
|--------|------|-------|
| Dev Backend | API + Database | All |
| ML Engineer | Semantic Parser | Phase 2 |
| Dev Frontend | Web UI | Phase 5+ |
| DevOps | Docker + Deploy | Phase 7 |
| QA | Testing | Phase 6 |

---

🚀 **Vamos acelerar esse projeto!** 🚀
