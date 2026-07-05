#!/bin/bash
# Instala a skill livro-didatico-erros no Claude Code (nível de usuário)
# Execute a partir de qualquer lugar: os caminhos são relativos a este script.
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.claude/skills/livro-didatico-erros"

echo "Instalando skill de $SRC em $DEST..."
mkdir -p "$DEST/assets" "$DEST/scripts" "$DEST/references"

cp "$SRC/SKILL.md" "$DEST/"
cp "$SRC/assets/style.css" "$DEST/assets/"
cp "$SRC/scripts/generate_livro.py" "$DEST/scripts/"
cp "$SRC/references/golden-example.md" "$DEST/references/"

echo "✅ Instalado! Estrutura:"
find "$DEST" -type f
