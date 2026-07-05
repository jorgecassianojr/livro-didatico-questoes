# livro-didatico-questoes

Skill do Claude Code que gera **mini-livros didáticos em HTML** a partir de questões
ERRADAS de concursos fiscais. O livro ensina o conteúdo como um livro-texto de verdade,
para o aluno fechar as lacunas de aprendizado e não errar mais — leitura pura, sem quiz.

## Estrutura

| Caminho | O que é |
|---|---|
| `SKILL.md` | A skill (instruções completas de geração) — fonte da verdade |
| `assets/style.css` | UI "Edição Editorial": papel marfim padrão + modo noturno navy/âmbar |
| `scripts/generate_livro.py` | Gerador HTML (6 seções/capítulo, sumário, diagnóstico, arsenal) |
| `references/golden-example.md` | Padrão de qualidade do dicionário de capítulo |
| `material-livro/` | Entrada: HTMLs/PDFs de questões erradas enviados pelo aluno |
| `output/` | Saída: livros gerados (HTML autocontido) |
| `docs/specs/` | Documentos de design |
| `install-skill.sh` | Sincroniza a skill para `~/.claude/skills/livro-didatico-erros/` |

## Workflow de uso

1. Aluno coloca os arquivos de questões erradas em `material-livro/`
2. Aluno pede "criar o livro" → a skill `livro-didatico-erros` é acionada
3. Fluxo: leitura integral → conferência de gabaritos → plano de capítulos
   (aguardar confirmação) → **modelo de 1 capítulo (aguardar aprovação)** →
   livro completo em `output/` com verificação automática das 6 seções

## Regras inegociáveis (detalhes no SKILL.md)

- Livro de **leitura pura**: 6 seções por capítulo, PROIBIDO quiz/teste/perguntas ao leitor
- **PROIBIDO** citar concurso/órgão de base, banca ou ano de origem das questões e
  quantidade de questões utilizadas — em qualquer parte do livro
- Sem "capítulos prioritários" e sem "checklist pré-prova" — ordem didática, leitura integral
- **Complementar lacunas é obrigatório** (inclusive questões sem comentário do professor)
- **Nunca inventar dados** — só afirmar com certeza absoluta; transcrições literais com
  `<mark>` nas palavras-chave
- Sempre gerar modelo de validação antes do livro completo

## Manutenção

Após editar SKILL.md, assets, scripts ou references, rode `bash install-skill.sh`
para atualizar a cópia instalada em `~/.claude/skills/livro-didatico-erros/`.
