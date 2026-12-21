# Segunda revisão da auditoria Claude • Docs • 21/12/2026

## Decisão

Manter main intacta. Aprovar a preparação das correções locais e uma simulação seletiva. Não aprovar a importação automática. A base da comparação é P3dro236/docs@3eb431d3199454387b9a604ec034cf8c6b703794. O ZIP de saída do Neon docs-neon-phase3-refinement-v2.zip não acompanhou a auditoria. Os 24 membros desse pacote aparecem no inventário do Claude. O hash declarado é 1784fc11f0d755157a8c943947a698ce9b7c83694597eccb6af7f01620c51cb6. Não validei esses bytes, a autoria, o diff final ou as execuções do Claude em PostgreSQL, Electron, CI e Next.js.

## Escopo e evidências

Li programaticamente os 78 arquivos do ZIP do Claude com CRC e decodificação UTF-8. As cópias avulsas dos dois pareceres são idênticas às internas. inventory.csv mostra registros de CSV ou linhas para outros arquivos. Os 527 hashes de referência conferem com o kit local e o SHA do contêiner também confere. Recalculei hashes de 162 documentos e confrontei os conjuntos de chaves dos 121 tickets, 32 casos, 162 notas, 539 registros de fonte, 232 referências e 135 gatilhos. Os conjuntos conferem. Revisão dirigida de scripts, textos, exemplos, tabelas e logs. Não é releitura semântica integral de todo o acervo ou verificação ao vivo de cada URL.

O resultado externo registrado é 71 completos, 12 parciais, 10 inconclusivos, 3 conflitantes. Lote A tem 2 parciais. B tem 4 completos, 6 parciais e 1 conflito. C tem 48 completos e 2 parciais. D tem 19 completos, 10 inconclusivos e 2 conflitos. E tem 2 parciais. Os 25 locais continuam separados. Só 4 dos 13 tickets A+B constam como completos. C+D contribuem com 67 dos 71 completos. Um ticket de 539 fontes pesa tanto quanto um único URL. Não usar 71/96 como nota de qualidade. GAP-066 deve ser reaberto se a alegação original for mantida sem evidência conforme F-20.

## Onde confiar e onde revisar

O Claude entregou boa triagem de riscos e reconheceu o escopo limitado. Seu ACCEPTED.csv tem 19 linhas, 14 operações de conteúdo e cinco grupos de dados auxiliares. BLOCKED.csv tem 15 linhas. GAP-032 é dividido entre edit candidato e fragmento bloqueado. GAP-028 requer os dois juntos. Não importar usando apenas o ID da tarefa. A simulação registrada nos logs aplicou inclusive itens bloqueados. Não há execução comprovando a combinação aceita isoladamente. A estabilidade de registry é compatível com um catálogo de metadados. A tabela logs/id-resolution-382.csv mostra 357 correspondências lexicais em títulos e 25 sem correspondência. Conferir navegação real. Ausência de palavra no título não prova link quebrado.

As 162 notas simuladas conferem com os cinco níveis registrados. 141 herdadas, oito revisões só de URL, 13 por fragmento e seção. A nota 84,54 e as 12 abaixo de 75 incluem material bloqueado. 84,83 é cenário hipotético. A simulação aritmética conservadora usa a nota antiga por arquivo salvo nos quatro alvos de add_fragment aceitos, para os quais usa revised_score. A096 conserva nota anterior porque a avaliação combina edit e fragmento. Resultado 84,21, sem estimar ajustes editoriais posteriores. Limite formal 85 e no máximo oito abaixo de 75. Na simulação integral seria preciso recuperar pelo menos quatro notas baixas e ainda atingir a média. Não alterar notas por meta.

Dos 12 abaixo de 75, quatro têm tarefa LOCAL com alvo individual exato em WORK.csv (A052, A072, A109, A120). A004, A006, A025, A081, A086, A091, A154 e A160 exigem vínculo explícito com uma ação ou reavaliação. A falta de ticket direto não prova ausência de trabalho indireto. Reavaliar notas antigas após correções já feitas. Não gerar mais texto para subir pontuação.

A coluna claude_opened em sources/source-map-review.csv tem 33 True e 506 False. Refere-se às linhas desse mapa. Não equivale a 506 fontes únicas não lidas em toda a pesquisa. scripts/gen_sources.py marca True por presença na tabela de URLs inclusive tentativas inconclusivas, e grava a mesma frase de procedência em cada linha. Isso não comprova cópia nem fraude. Das 232 referências, 177 têm indício de data usada como versão, 53 candidatas e duas abertas. O classificador utiliza expressões regulares e rótulos do Neon. Não aprovar as 53 em bloco. M-06 formal mede artigos com fundamentação suficiente. M-07 inclui também citações locais. Um suplemento preenchido não encerra esses controles. A mesma data em várias linhas é compatível com trabalho no mesmo dia.

Em scripts/gen_decisions.py a resposta padrão concorda sem releitura. 22 dos 32 casos recebem esse texto. A094 e A097 merecem reabertura. Comparar as 11 lacunas sugeridas com tarefas existentes. Em AGY-NEXT e HUMAN-DECISIONS, corrigir a leitura do contrato. A cláusula de fragmentos aditivos coexiste com proposed-edits.csv para substituições exatas. Minha redação anterior podia confundir essas duas operações. Uma nova versão deve dizer explicitamente qual regra vale por artefato.

## Prioridade de segurança

A008, knowledge/ai/rag-and-embeddings.md, linhas 35 e 47–69. O texto exige tenant e permissões, mas a junção final usa somente id. Quando id é local ao tenant, outro registro pode entrar. test_join.py demonstra a condição com SQLite em memória e autorização booleana sintética. O caso por id retornou três registros, o par tenant/id dois e o par mais autorização apenas um. O teste isola o predicado relacional, não reproduz ranqueamento nem RLS. Em sistemas com ID global ou RLS efetiva o resultado pode diferir. Nenhum incidente em produção foi demonstrado. Corrigir a base independentemente de aceitar a otimização. Verificar autorização antes de selecionar candidatos e na leitura final, sem imprimir material confidencial.

O log HNSW é evidência de um plano específico, com 50 mil linhas, um tenant e uma medição por variante. Em tests/gap038-hnsw.sql a geração dos vetores usa subconsulta não correlacionada. Verificar diversidade com COUNT DISTINCT antes de interpretar tempos. O teste não mede recall por tenant. Repetir com dados distintos, distribuição desigual, filtros e empates. Ordenar depois do LIMIT desempata apenas o conjunto já selecionado. Não garante quem entra no corte. Comparar busca exata, recall@k e p95 aquecido. A troca para índice pode alterar resultados.

## Parecer arquitetural

Manter o acervo e congelar expansão geral até medir uso. A estimativa de tokens totais depende de tokenizador e não indica o que entra no contexto. Escolher dez cenários reais inicialmente, cinco triviais ou negativos e cinco com decisões importantes. Exemplos incluem botão, retomada de projeto, sincronização offline, isolamento de dados e projeto de aluno com tempo limitado. Comparar sem biblioteca, apenas núcleo e núcleo com carregamento seletivo. Repetir três vezes por condição com modelo e ferramentas iguais. Medir aceitação, regressões, perguntas dispensáveis, tokens, tempo e arquivos lidos. Tratar qualquer vazamento ou ação sem autorização como falha. Não declarar eficiência com base no tamanho do repositório.

Experimentar uma seção curta de decisão em cinco artigos, preservando IDs e links. Medir antes de migrar 162 arquivos. Mover exemplos extensos somente se houver ganho. Testar fatos voláteis num único domínio com URL estável, versão quando existir, data, gatilho e dono. Não criar catálogo paralelo obrigatório sem benefício demonstrado. Manter UX, estilos e produtos sob demanda. Exemplos de alto risco recebem testes primeiro. Não executar automaticamente conteúdo recebido de agentes. Manter pesquisa e verificação independentes com uma lista de trabalho por mudança.

## Consultas externas dirigidas em 21/12/2026

- https://www.electronjs.org/blog/electron-45-0 • remoção de shims em preload sandboxed. Não cobre todos os detalhes do fragmento.
- https://github.com/pgvector/pgvector#iterative-index-scans • filtro em índices aproximados e quantidade retornada.
- https://nextjs.org/docs/app/api-reference/functions/revalidateTag • max admite leitura obsoleta. Conferir expectativa de leitura imediata.
- https://docs.astral.sh/ruff/settings/#lint_mccabe_max-complexity • C901 e McCabe.
- https://www.anthropic.com/engineering/multi-agent-research-system • comparador é chat nas duas medições.
- https://github.blog/changelog/2025-10-28-upcoming-deprecation-of-codeql-action-v3/ • anúncio de descontinuação. Confirmar ambiente de destino.

Os CSVs preservam trechos originais em inglês. Importe como texto. O parecer por achado é uma segunda revisão do Claude e não um atestado sobre arquivos ausentes do Neon.
