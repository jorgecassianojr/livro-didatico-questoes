# Design — Skill livro-didatico-erros v3 "Edição Editorial"

Data: 2026-07-05 · Status: implementado e validado pelo aluno

## Objetivo

Evoluir a skill v2 para: (a) UI de livro editorial premium, mais bonita e legível;
(b) livro de **leitura pura** (sem quiz); (c) regras de conteúdo definidas pelo aluno.

## Decisões (validadas com o aluno)

1. **Visual**: livro editorial (papel marfim, tipografia serifada) aproveitando elementos
   do dark premium anterior como **modo noturno** navy/âmbar. Rejeitado: layout "study app"
   com sidebar e quiz pontuado — "é um livro, não um app".
2. **S7 (Teste Rápido) removida** → 6 seções: 📖 Conteúdo · ⚖️/🛠️ Fundamentos ·
   📊 Tabelas · ⚠️ Pegadinhas · 🔄 Confusões · 📌 Resumo.
3. **Livro único** por remessa de material (até 8 capítulos por arquivo; divide se passar).
4. **Saída**: `output/` na raiz do projeto (corrigido o antigo `/mnt/user-data/outputs`).
5. **Sem metadados de origem** no livro: concurso, órgão, banca, ano e quantidade de
   questões são proibidos em qualquer parte (correção do aluno). Banca só genericamente.
6. **Diagnóstico** sem colunas banca/ano e sem "capítulos prioritários"; **Arsenal** sem
   "checklist pré-prova" — o aluno lê o livro inteiro, em ordem didática.
7. **Complementação obrigatória** de lacunas (ex.: questão sem comentário do professor),
   com pensamento estendido e sem inventar dados (certeza absoluta ou omite).

## Design system (assets/style.css)

- **Tokens claro**: papel `#F9F5EC`, tinta `#2A241A`, bronze `#9C6B1D`, navy `#243B63`,
  semânticas (vermelho/verde/azul/laranja) em tons editoriais.
- **Tokens noturno** (`body.dark`): fundos `#131A2C/#1A2340`, âmbar `#E3A93C`,
  texto marfim — herda a identidade do tema v2.
- **Tipografia**: Fraunces (display), Source Serif 4 (leitura), Archivo (rótulos/tabelas).
- **Assinaturas visuais**: abertura de capítulo com numeral gigante + carimbo de gravidade
  rotacionado; sumário com pontilhado de índice; capitular na S1; `<mark>` dourado com
  brilho no noturno para palavras-chave de dispositivos.
- Impressão dedicada, responsivo ≤640px, `prefers-reduced-motion` respeitado.

## Gerador (scripts/generate_livro.py)

- `gen_chapter`: 6 seções com classes `sec-s1..sec-s6` (validação por classe, independe
  do rótulo do S2); `s2_label` opcional para temas técnicos
  ("🛠️ Fundamentos Técnicos e Referências").
- `gen_sumario`: índice editorial; `gen_diagnostico`: mapa + assuntos prioritários
  (sem capitulos_prio); `gen_arsenal`: tabelas + pegadinhas + confusões (sem checklist).
- `generate_modelo`: 1 capítulo com caixa de validação; `generate`: divisão equilibrada,
  navegação entre partes, validação automática de seções e de HTML.

## Primeiro livro gerado (validação da v3)

`output/livro-tecnologia-da-informacao.html` — 7 capítulos a partir do material em
`material-livro/`: ciclo de vida da informação; Data Science×BI×Big Data; governança de
dados; data literacy; governança de IA; integridade referencial/CASCADE; modelagem ER.
Modelo do Cap. 3 aprovado pelo aluno antes da geração completa.
