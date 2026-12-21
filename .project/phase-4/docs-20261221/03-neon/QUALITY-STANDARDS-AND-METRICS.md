# Padrões de Qualidade, Critérios de Entrega e Métricas Mensuráveis — Pesquisa Fase 2 (`docs` / Gemini Neon)

- **Escopo de referência**: Pedido de pesquisa Fase 2 (`NEON-READY.md`, `gaps.csv`, `context-pack.md`)
- **Baseline do repositório `docs`**: `0.1.0` (`2026-12-21`)
- **Universo avaliado**: **382 lacunas pesquisáveis** em `knowledge/` (`32` operações `extend` sobre `11` artigos parciais existentes + `350` operações `add` de novos artigos), distribuídas em `17` domínios (`P1: 106`, `P2: 226`, `P3: 50`)
- **Uso deste documento**: Serve simultaneamente como **especificação de qualidade para o Gemini Neon** (pode ser anexado junto ao `NEON-READY.md`) e como **rubrica objetiva de auditoria e aceite na Fase 3** (importação local via `AGY-RETURN.md`).

---

## 1. Princípio de Qualidade e Barra Esperada

A biblioteca `docs` é um **guia operacional de engenharia para agentes e desenvolvedores**, não uma enciclopédia genérica nem um resumo superficial. A entrega da Fase 2 só atinge o nível esperado quando um agente de engenharia consegue ler um artigo de `knowledge/` e **tomar uma decisão técnica fundamentada, segura, proporcional ao porte do sistema e rastreável a fontes primárias versionadas**.

### Regra de Ouro
- **Precisão verificável acima de volume**: é preferível classificar um tópico como `unresolved` (com justificativa clara em `unresolved.md`) do que preencher uma lacuna com afirmações genéricas, desatualizadas ou não verificadas.
- **Extensão cirúrgica acima de reescrita**: nos `11` artigos parciais existentes (`32` IDs `extend`), o conhecimento local já aprovado na Fase 1 deve ser **enriquecido aditivamente**, nunca sobrescrito integralmente.
- **Zero vazamento de escopo**: nada fora de `knowledge/` pode ser criado, modificado ou substituído (`core/`, `agents/`, `commands/`, `workflows/`, `skills/`, `templates/`, `scripts/`, `adapters/`, `vendor/`, `registry/`, `prompts/`, `maintenance/`, `integrations/` e arquivos raiz são estritamente somente leitura).

---

## 2. Os 6 Pilares do Nível de Qualidade Esperado

### Pilar 1 — Rigor Técnico e Fundamentação Primária Versionada
- Basear decisões em **fontes primárias oficiais e versionadas**: RFCs, W3C/WCAG 2.2, OWASP (ASVS, Top 10, API Security Top 10, LLM Top 10), NIST SSDF, especificações de linguagem/protocolo e documentações oficiais/LTS.
- Cada citação deve trazer obrigatoriamente: **URL**, **autor/organização**, **versão/edição exata**, **data de consulta** e **alegação específica sustentada**.
- Separar explicitamente:
  1. **Fatos estáveis** (especificações, invariantes matemáticos/protocolares);
  2. **Trade-offs dependentes de contexto** (escala, equipe, orçamento, latência);
  3. **Incertezas ou divergências da indústria**, registrando conflitos materiais e **gatilhos de revisão/expiração** (ex.: nova major release ou revisão normativa).
- Para tópicos regulatórios/jurídicos (`knowledge.security.lgpd`, `knowledge.security.gdpr`, `knowledge.security.consent`, `knowledge.security.privacy`), sinalizar expressamente que interpretações legais exigem **aconselhamento jurídico qualificado**.

### Pilar 2 — Profundidade Decisória (Antítese de Conteúdo Genérico)
- Todo artigo novo (`operation=add`) deve responder com concretude a **quando usar**, **quando NÃO usar** (contraexemplos concretos), **como funciona na prática** (mecanismo + exemplo trabalhado realista e coerente com a versão citada), **quanto custa manter** (setup + operação contínua), **como falha em produção** (riscos e anti-padrões) e **qual é a alternativa mais simples + caminho de migração**.
- Não duplicar diretrizes genéricas comuns já presentes em `core/` ou em outros artigos: referenciar o ID canônico correspondente (em link relativo se o arquivo existir, ou em *backticks* como `` `knowledge.security.threat-modeling` `` se o par ainda não existir na baseline).

### Pilar 3 — Aderência às Políticas da Biblioteca `docs`
- **Idioma e portabilidade**: deliverables 100% em **Inglês técnico claro**, UTF-8 **sem BOM**, Markdown padrão portável (links relativos apenas; **sem** `[[wikilinks]]`, **sem** caminhos absolutos de sistema de arquivos).
- **UX e Design (`core/design-policy.md`)**: avaliação *task-first* (impacto mensurável na tarefa do usuário); **proibidos bans estéticos genéricos** (não banir cards, gradientes ou densidade de forma absoluta); exigir suporte a mobile web, tema do sistema + claro/escuro explícito, `prefers-reduced-motion` e **WCAG 2.2 AA**; **nunca** recomendar comparação automatizada de screenshots contra mockups.
- **Aprovações e Git (`core/approvals.md`, `core/git-policy.md`)**: preservar gates explícitos de aprovação humana antes de implementação inicial, mudanças arquiteturais, gastos/recursos faturados, deploys, merge em `main`, operações de PR e remoção de código morto/dependências não usadas.

### Pilar 4 — Integridade Estrutural, Schema e Consolidação
- Frontmatter YAML 100% aderente ao validador real do repositório (`scripts/validate.py` e `scripts/index.py`):
  - Chaves obrigatórias: `id`, `title`, `kind: knowledge`, `domain`, `status: active`, `version: 0.1.0`, `aliases`, `covers`, `tags`, `depends_on`, `related`, `sources`, `updated`.
- `depends_on` estritamente **acíclico** e apontando apenas para IDs canônicos reais existentes (referências mútuas vão em `related`).
- **Consolidação multi-ID permitida com controle**: tópicos muito próximos do mesmo domínio podem compartilhar um arquivo canônico **desde que**:
  1. Todos os IDs atendidos estejam listados em `covers:` no frontmatter;
  2. Cada ID possua seção/heading dedicado no corpo do artigo;
  3. Cada ID tenha sua própria linha em `manifest.csv` apontando para `path` + `target_heading`;
  4. Nenhum `id` existente seja renomeado ou duplicado.

### Pilar 5 — Segurança, Licenciamento e Higiene do Pacote
- Texto original e exemplos originais; **zero** cópia *verbatim* de documentação proprietária ou guias sob copyright restritivo.
- Respeito às licenças upstream (não duplicar nem reempacotar `heydamir/unslop` / `vendor/unslop/`).
- Pacote `docs-neon.zip` estritamente textual (`.md` e `.csv`): **zero** scripts executáveis, **zero** symlinks, **zero** caminhos absolutos ou *path traversal* (`..`), **zero** colisões de maiúsculas/minúsculas, **zero** segredos, **zero** dados pessoais ou caminhos locais.

### Pilar 6 — Honestidade Operacional e Rastreabilidade
- **Nunca** afirmar ter inspecionado o computador do usuário ou executado comandos/testes locais.
- Marcar explicitamente **todo exemplo de código ou configuração não executado** (ex.: `*(unexecuted example)*`).
- Calcular `sha256` hexadecimal minúsculo sobre os bytes reais entregues em `content/` (ou declarar `unavailable` explicitamente — nunca fabricar hash).

---

## 3. Padrões Obrigatórios de Entrega (Contratos dos Artefatos)

A entrega da Fase 2 deve vir empacotada em um único arquivo **`docs-neon.zip`** (ou, caso a geração de ZIP seja tecnicamente indisponível no ambiente do Neon, em lotes sequenciais claramente rotulados acompanhados da declaração explícita de que nenhum ZIP foi gerado), contendo exatamente esta estrutura:

| Artefato no `docs-neon.zip` | Contrato Obrigatório | Regra de Verificação |
|---|---|---|
| `content/knowledge/<domain>/<topic>.md` | Artigos novos (`operation=add`) com YAML frontmatter completo + **todas as 6 seções obrigatórias** de `templates/KNOWLEDGE.md`:<br>1. `## Problem, Applicability, and Counterexamples`<br>2. `## Mechanism and Worked Example`<br>3. `## Implementation Cost and Maintenance`<br>4. `## Risks, Anti-Patterns, and Compatible Approaches`<br>5. `## Simpler Alternatives and Migration Path`<br>6. `## Versioned Primary References` | UTF-8 sem BOM; inglês técnico; zero stubs; exemplos não executados sinalizados; links relativos válidos |
| `content/...` *(pacotes aditivos para `extend`)* | Seções aditivas separadas e endereçadas por `target_heading` (`## Versioned Primary References`, `## Phase 2 Research Gaps` ou subseção `###` nomeada) para os `32` IDs dos `11` artigos parciais | Não sobrescreve o arquivo existente integralmente; resolve os itens listados em `missing_sections` do `gaps.csv` |
| `manifest.csv` | Colunas exatas na ordem:<br>`id,path,operation,target_heading,baseline,status,sources,sha256` | Exatamente **382 linhas de dados** (1:1 com `gaps.csv`); `operation ∈ {add, extend}`; `baseline = 0.1.0`; `status ∈ {completed, partial, unresolved}`; `path` relativo a `content/` |
| `sources.md` | Bibliografia deduplicada de todas as fontes primárias consultadas | Cada entrada contém: URL, autor/organização, versão/edição, data de consulta, nota de licença e lista de IDs suportados |
| `unresolved.md` | Catálogo de todos os itens `partial` ou `unresolved` do `manifest.csv` | Para cada item: ID, motivo exato, fonte primária faltante ou conflito em aberto e próxima verificação recomendada |
| `validation.md` | Relatório de autochecagem executado pelo Neon antes do empacotamento | Contagem de cobertura de IDs, checagem de links, checagem de duplicação de caminhos/IDs, verificação de licenças/sanitização, integridade do ZIP e declaração de exemplos não executados |
| `AGY-RETURN.md` | Prompt executável em linguagem natural para o agente local da Fase 3, especializado a partir da Seção 7 do `NEON-READY.md` | Nome real do arquivo (`docs-neon.zip`), contagens exatas (`completed`, `partial`, `unresolved`), lista de IDs `unresolved`, e os **5 gates de importação preservados integralmente** (quarentena, reconciliação, branch de propósito, validação, aprovação Git) |

---

## 4. Métricas Mensuráveis e Critérios de Avaliação

A avaliação da entrega opera em **três camadas complementares**:
1. **Hard Gates Bloqueantes (Passa/Falha — 100% obrigatórios)**;
2. **KPIs Quantitativos de Qualidade e Cobertura (mensuráveis automaticamente/semi-automaticamente)**;
3. **Rubrica Qualitativa por Amostragem (escala 0–100 aplicada na revisão técnica da Fase 3)**.

### 4.1. Camada 1 — Hard Gates Bloqueantes (Critérios Eliminatórios)

Qualquer violação em um Hard Gate **bloqueia a importação** do lote inteiro (para gates de pacote) ou **coloca o item em quarentena** (para gates por artigo) até correção.

| ID | Gate Bloqueante | Métrica Exata | Critério de Aprovação | Como Medir na Fase 3 |
|---|---|---|---|---|
| `G-01` | **Segurança do Arquivo ZIP** | Contagem de entradas proibidas (`..`, path absoluto, symlink, executável, colisão de case, destino fora de `knowledge/`) | **`= 0`** | Inspeção pré-extração do catálogo ZIP em diretório isolado |
| `G-02` | **Reconciliação 1:1 do `manifest.csv`** | `(IDs no manifest ∩ IDs no gaps.csv)` e contagem de linhas | **`382 / 382` (100%)**, `0` IDs extras, `0` duplicados, `0` omitidos | Script de diff entre `manifest.csv` e `gaps.csv` |
| `G-03` | **Integridade Criptográfica (`sha256`)** | Divergências entre `sha256` declarado e hash real dos bytes em `content/` | **`= 0` divergências** *(itens com `unavailable` entram em revisão manual como `unverified`)* | Recálculo SHA-256 sobre os arquivos extraídos |
| `G-04` | **Preservação dos 11 Artigos Parciais** | Operações `extend` que tentam sobrescrever arquivo inteiro ou remover seções locais aprovadas | **`= 0` sobrescritas integrais** (`32/32` aditivos por `target_heading`) | Diff triplo (`baseline 0.1.0` vs. arquivo local vs. seção proposta) |
| `G-05` | **Validador Estrutural do Repositório** | Erros/warnings em `scripts/validate.py` e `scripts/index.py --strict` após aplicação em branch de propósito | **`0` erros, `0` warnings** (`0` links quebrados, `0` ciclos `depends_on`, `0` BOMs, `0` caminhos locais/segredos) | `python scripts/validate.py --root . --json` e `python scripts/index.py --root . --strict --json` |
| `G-06` | **Unicidade e Alcançabilidade do Grafo** | Duplicatas exatas em `duplicates.py` e nós inalcançáveis em `graph.py` | **`0` duplicatas exatas**, **`0` nós inalcançáveis** | `python scripts/duplicates.py --root . --json` e `python scripts/graph.py --root . --json` |
| `G-07` | **Licenciamento e Originalidade** | Cópias *verbatim* não autorizadas ou reempacotamento de `vendor/unslop/` | **`= 0` violações** | Checagem de `sources.md`, auditoria de trechos e verificação de exclusões |
| `G-08` | **Integridade do `AGY-RETURN.md`** | Presença dos 5 gates da Fase 3 + consistência numérica com `manifest.csv` | **`5/5` gates preservados** e **`0` divergências** de contagem | Comparação estrutural contra Seção 7 do `NEON-READY.md` e `manifest.csv` |

---

### 4.2. Camada 2 — KPIs Quantitativos de Cobertura e Qualidade

| ID | Indicador (KPI) | Fórmula / Definição | Meta Ideal (Excelência) | Mínimo Aceitável (Aprovação) | Zona de Alerta / Quarentena |
|---|---|---|---:|---:|---|
| `M-01` | **Taxa de Completude `P1` (Bloqueantes)** | `(IDs P1 com status=completed) / 106` | **`100%`** (`106/106`) | **`>= 95%`** (`>= 101/106`) com restante justificado em `unresolved.md` | `< 95%` em `P1` exige nova rodada focada antes de fechar a Fase 2 |
| `M-02` | **Taxa de Completude `P2` (Prática Comum)** | `(IDs P2 com status=completed) / 226` | **`>= 95%`** (`>= 215/226`) | **`>= 85%`** (`>= 192/226`) com restante em `unresolved.md` | `< 85%` exige lote complementar por domínio |
| `M-03` | **Taxa de Completude `P3` (Especialistas)** | `(IDs P3 com status=completed) / 50` | **`>= 90%`** (`>= 45/50`) | **`>= 70%`** (`>= 35/50`) com restante em `unresolved.md` | `< 70%` ou domínios inteiros vazios sem justificativa |
| `M-04` | **Resolução dos `32` Gaps `extend`** | `(IDs extend com missing_sections atendidas) / 32` | **`100%`** (`32/32`) | **`>= 95%`** (`>= 31/32`) | Qualquer artigo parcial sem tabela de referências primárias versionadas |
| `M-05` | **Conformidade Estrutural de Template (`add`)** | `(Artigos add com 6/6 headings obrigatórios de KNOWLEDGE.md) / (Total add entregues)` | **`100%`** | **`100%`** | Qualquer artigo `completed` faltando uma das 6 seções é rebaixado para `partial` ou quarentenado |
| `M-06` | **Taxa de Fundamentação Primária Versionada** | `(Artigos completed com >= 2 fontes primárias completas, ou >= 1 quando padrão único canônico) / (Total completed)` | **`100%`** | **`>= 98%`** (com `0%` de artigos sem fonte primária) | Qualquer artigo `completed` com `0` fontes primárias ou sem versão/data de consulta vai para quarentena |
| `M-07` | **Completude de Citação por Referência** | `(Entradas em sources.md e tabelas locais com 5/5 campos: URL, autor/org, versão, data, claim) / (Total de citações)` | **`100%`** | **`>= 98%`** | Citações sem URL verificável ou sem versão aplicável em padrões críticos (OWASP, WCAG, RFC, LTS) |
| `M-08` | **Cobertura de Contraexemplos e Alternativa Simples** | `(Artigos add com contraexemplo explícito de "quando NÃO usar" + alternativa mais simples + migração) / (Total add)` | **`100%`** | **`100%`** | Artigo puramente descritivo sem limites/contraexemplos é reprovado na revisão técnica |
| `M-09` | **Zero Stubs e Sinalização de Exemplos** | Contagem de marcadores de preenchimento (`TBD`, `TODO`, `coming soon`) + `%` de blocos de código não executados devidamente sinalizados | **`0` stubs** e **`100%` sinalizados** | **`0` stubs** e **`100%` sinalizados** | Qualquer stub contado como `completed` invalida o status do item |
| `M-10` | **Precisão de Consolidação Multi-ID** | `(Arquivos multi-ID com covers completo + heading por ID + linhas individuais no manifest.csv) / (Total de arquivos multi-ID)` | **`100%`** | **`100%`** | IDs "escondidos" sem heading próprio ou fora de `covers:` são rejeitados |
| `M-11` | **Aderência a Políticas Específicas do `docs`** | Conformidade em: (a) UX/Design task-first sem bans absolutos nem diff de screenshots; (b) approval gates em Ops/Eng; (c) aviso jurídico em `lgpd`/`gdpr`/`privacy`/`consent` | **`100%`** | **`100%`** | Violação direta de `core/design-policy.md`, `core/approvals.md` ou `core/security-policy.md` bloqueia o arquivo |
| `M-12` | **Consistência Cruzada entre Artefatos** | Divergências numéricas entre `manifest.csv`, `content/`, `sources.md`, `unresolved.md`, `validation.md` e `AGY-RETURN.md` | **`0` divergências** | **`0` divergências** | Contagens divergentes exigem reconciliação antes de importar |
| `M-13` | **Sinalização de Conflitos e Expiração** | `%` de tópicos em domínios de alta mutação (`ai`, `frontend`, `security`, `platforms`, `operations`) que explicitam versão-alvo e gatilho de revisão/expiração | **`>= 90%`** | **`>= 75%`** | Recomendações voláteis apresentadas como verdades atemporais sem versão |

---

### 4.3. Camada 3 — Rubrica Qualitativa por Artigo (Escala `0–100`)

Aplicada pelo revisor independente na Fase 3 sobre uma **amostra obrigatória estratificada**:
- **100%** dos `11` pacotes aditivos `extend` (`32` IDs);
- **100%** dos artigos `P1` de `security`, `architecture` e `collaboration`;
- **Mínimo de 15%** de amostra aleatória estratificada nos demais domínios `P1`/`P2`/`P3` (garantindo ao menos 2 artigos por domínio).

| Dimensão | Peso | Nota Máxima (4/4) | Nota Aceitável (3/4) | Insuficiente (<= 2/4 — Quarentena) |
|---|---:|---|---|---|
| **1. Rigor Técnico e Fontes Primárias** | **30%** | Fatos precisos para a versão citada; `>= 2` fontes primárias oficiais verificáveis; distingue fato, trade-off e incerteza; gatilho de revisão claro. | Fatos corretos e fonte primária válida; pequenas lacunas em trade-offs ou gatilho de revisão. | Afirmação incorreta/obsoleta, fonte secundária/blog não autoritativo como única base, ou citação sem versão. |
| **2. Utilidade Decisória e Profundidade** | **25%** | Problema real, critérios claros de aplicabilidade, contraexemplos concretos, exemplo trabalhado realista, custo de setup/manutenção e caminho de migração acionável. | Todas as 6 seções presentes e corretas, com exemplo funcional porém um pouco resumido. | Texto genérico/enciclopédico ("manual de definições"), exemplo trivial irrealista ou ausência de contraexemplos. |
| **3. Conformidade Estrutural e Schema** | **15%** | Frontmatter perfeito, links relativos corretos, `covers:`/`depends_on`/`related` precisos, pronto para `validate.py` e `index.py` com 0 ajustes. | Pequeno ajuste cosmético de tag/alias, sem erro no `validate.py`. | Chaves faltantes, links quebrados, `[[wikilinks]]`, `depends_on` cíclico ou inválido. |
| **4. Alinhamento às Políticas do `docs`** | **15%** | 100% consistente com `core/*` (UX task-first, approval gates, segurança, aviso jurídico quando aplicável) e sem duplicar regras já canônicas. | Alinhado às políticas, com leve redundância não contraditória. | Contradiz `core/design-policy.md`, `core/approvals.md`, `core/git-policy.md` ou `core/security-policy.md`. |
| **5. Clareza, Concisão e Portabilidade** | **15%** | Inglês técnico limpo, direto e escaneável por humanos e agentes; exemplos não executados marcados; zero ruído. | Claro e portável, com leve verbosidade. | Confuso, excessivamente verboso, mistura idiomas ou omite marcação de exemplo não executado. |

**Faixas de Decisão da Rubrica (por artigo avaliado):**
- **`90–100` (Excelência)**: Aprovar e integrar diretamente na branch de importação.
- **`75–89` (Aprovado com ressalvas)**: Aprovar para integração registrando ajustes menores em backlog de melhoria (`/improve`) ou corrigindo pontualmente no commit de importação.
- **`< 75` (Abaixo da barra)**: **Quarentenar o ID** (não integrar na biblioteca; registrar motivo no relatório da Fase 3 e reencaminhar para rodada corretiva).

**Critério de Aprovação do Lote Completo:**
- `100%` dos Hard Gates (`G-01`..`G-08`) aprovados;
- Todos os KPIs (`M-01`..`M-13`) no mínimo aceitável ou superior;
- Média da amostra qualitativa **`>= 85/100`**, com **`<= 5%`** de itens da amostra abaixo de `75` (e nenhum item `< 75` integrado sem correção).

---

## 5. Matriz de Decisão na Recepção (Fase 3)

| Cenário Detectado na Fase 3 | Ação Obrigatória | Destino do Item / Lote |
|---|---|---|
| Falha em `G-01` (segurança ZIP: path traversal, executável, symlink, escrita fora de `knowledge/`) | **Rejeitar o arquivo inteiro** antes da extração na árvore do repo | Solicitar reempacotamento limpo ao Neon |
| Falha em `G-04` (tentativa de sobrescrever artigo parcial existente) ou `G-07` (plágio/licença) | **Quarentenar os arquivos afetados**; importar apenas itens limpos se o resto passar | ID permanece `partial`/`missing` no `coverage.csv` |
| Falha em `G-05`/`G-06` (link quebrado, frontmatter inválido, ciclo `depends_on`) | Corrigir apenas se for erro mecânico trivial **ou** quarentenar o arquivo se afetar conteúdo técnico | Revalidar 100% com `validate.py`, `index.py --strict`, `duplicates.py`, `graph.py` |
| Item marcado como `unresolved` em `manifest.csv` e `unresolved.md` | **Aceitar a honestidade** (não penalizar como erro de schema); manter `missing`/`partial` no `coverage.csv` | Entra na fila de pendências explícitas do relatório da Fase 3 |
| Item com `sha256=unavailable` | Extrair em quarentena e sinalizar como `unverified` no relatório | Exige revisão manual antes de promover para `staging` |
| Nota `< 75` na rubrica qualitativa | **Quarentenar o ID** sem descartar o lote íntegro | Devolver lista exata de IDs + motivos para refinamento |

---

## 6. Checklist Executável de Validação na Fase 3 (Comandos e Verificações)

Ao receber `docs-neon.zip` do Gemini Neon e executar o protocolo de `AGY-RETURN.md` em uma branch de propósito a partir de `staging` (ex.: `docs/phase-2-neon-import`), validar nesta ordem exata:

1. **Quarentena e Auditoria do Pacote (antes de tocar no repositório)**
   - Inspecionar entradas do ZIP (zero `..`, zero caminhos absolutos, zero symlinks, zero executáveis, zero arquivos fora de `content/knowledge/` + metadados de raiz).
   - Extrair em diretório temporário isolado fora do repositório.
   - Reconciliar `manifest.csv` contra `gaps.csv` (`382/382` IDs exatos) e verificar `sha256` byte-a-byte.
2. **Aplicação Segura (`add` inéditos + `extend` aditivos)**
   - Confirmar que nenhum `add` sobrescreve arquivo existente.
   - Comparar os `11` arquivos parciais (`baseline 0.1.0` vs. local vs. seção aditiva) preservando 100% das decisões aprovadas.
   - Atualizar `knowledge/README.md` com o índice dos novos artigos integrados.
3. **Suite Automatizada da Biblioteca `docs` (todos com saída `0`)**
   ```text
   python scripts/index.py --root . --strict --json
   python scripts/validate.py --root . --json
   python scripts/duplicates.py --root . --json
   python scripts/graph.py --root . --json
   python scripts/audit.py --root . --coverage <caminho-coverage-atualizado> --json
   python scripts/doctor.py --root . --json
   ```
4. **Auditoria Qualitativa e Revisão Independente**
   - Aplicar a rubrica da Seção 4.3 na amostra estratificada obrigatória por revisor independente.
   - Confirmar ausência de dados pessoais, segredos, caminhos locais e exemplos executáveis não autorizados.
5. **Relatório Final e Gates de Git**
   - Registrar contagens exatas: `accepted`, `quarantined/rejected`, `partial`, `unresolved`, revisão Git e procedimento de rollback.
   - Commitar atomicamente em Inglês (Conventional Commits) na branch de propósito e integrar em `staging` somente com checks verdes; **nunca** fazer merge em `main`, PR, push não autorizado ou deploy sem aprovação explícita.
