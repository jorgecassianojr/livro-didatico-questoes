#!/usr/bin/env python3
"""
generate_livro.py — Gerador de HTML para livro-didatico-erros (v3 "Edição Editorial").

Mudanças v3:
  - 6 seções por capítulo (S7 Teste Rápido removida — livro de leitura pura)
  - UI editorial premium: light "papel" por padrão + edição noturna (dark navy/âmbar)
  - S2 com rótulo flexível: "⚖️ Dispositivos Legais" (default) ou rótulo técnico
    via chave opcional `s2_label` (ex.: "🛠️ Fundamentos Técnicos e Referências")
  - Sumário editorial com pontilhado (substitui a nav-bar de pílulas)
  - Todos os capítulos abertos por padrão (leitura corrida)
  - Validação de seções por classe CSS (independe do rótulo do S2)

Uso:
    from generate_livro import generate
    generate(capitulos, 'output',
             livro_title="...", disciplina="...", temas_resumo="...",
             diagnostico=DIAGNOSTICO_DICT, arsenal=ARSENAL_DICT)

    # Para modelo de validação (1 capítulo):
    from generate_livro import generate_modelo
    generate_modelo(capitulo, 'output', livro_title="...", disciplina="...")

Estrutura de cada capítulo (dicionário):
    n             : int    — número do capítulo (1, 2, 3...)
    title         : str    — título do capítulo
    gravidade     : str    — classe CSS: "g-alta" | "g-media" | "g-baixa"
    gravidade_lbl : str    — label: "Muitos erros" | "Alguns erros" | "Poucos erros"
    tema          : str    — ex: "TI — Governança de Dados"
    qtd_erros     : int    — quantidade de erros nesse tema

    s1_conteudo   : str    — S1 📖 O que você precisa saber (HTML)
    s2_legais     : list   — S2 ⚖️/🛠️: [("título","transcrição/fundamento HTML"), ...]
                             Pode ser [] ou None se realmente não houver referências
    s2_label      : str    — (opcional) rótulo do S2; default "⚖️ Dispositivos Legais"
    s3_tabelas    : str    — S3 📊 Tabela(s) Comparativa(s) (HTML)
    s4_pegadinhas : str    — S4 ⚠️ Pegadinhas da Banca (HTML)
    s5_confusoes  : str    — S5 🔄 Pontos de Confusão (HTML)
    s6_resumo     : str    — S6 📌 Resumo do Capítulo (HTML, itens <li>)
"""
import os
import re
import math
import unicodedata


# ─── Slug seguro para nomes de arquivo ────────────────────────────────────────

def _safe_slug(text, max_len=30):
    """Gera slug seguro: remove acentos, caracteres especiais, limita tamanho."""
    if not text:
        return "erros"
    nfkd = unicodedata.normalize('NFKD', text)
    ascii_text = nfkd.encode('ascii', 'ignore').decode('ascii')
    slug = re.sub(r'[^a-zA-Z0-9]+', '-', ascii_text.lower()).strip('-')
    slug = re.sub(r'-+', '-', slug)
    return slug[:max_len].rstrip('-') or "erros"


# ─── Sanitização de HTML entities ─────────────────────────────────────────────

def sanitize_legal_text(text):
    """Sanitiza texto legal para HTML seguro, preservando tags intencionais.
    Escapa < e > que não fazem parte de tags HTML válidas."""
    if not text:
        return text
    protected = {}
    tag_pattern = re.compile(r'<(/?)(\w+)([^>]*)>')
    valid_tags = {'p', 'em', 'strong', 'mark', 'div', 'br', 'span', 'table',
                  'thead', 'tbody', 'tr', 'th', 'td', 'ul', 'ol', 'li', 'a',
                  'details', 'summary', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
                  'sup', 'sub', 'blockquote', 'label', 'input'}
    counter = 0
    def protect_tag(m):
        nonlocal counter
        if m.group(2).lower() in valid_tags:
            key = f"__TAG{counter}__"
            protected[key] = m.group(0)
            counter += 1
            return key
        return m.group(0)
    result = tag_pattern.sub(protect_tag, text)
    result = result.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    for key, val in protected.items():
        result = result.replace(key, val)
    result = re.sub(r'&amp;(#?\w+;)', r'&\1', result)
    return result


# ─── Validação de chaves obrigatórias ─────────────────────────────────────────

REQUIRED_KEYS = ['n', 'title', 'gravidade', 'gravidade_lbl', 'tema',
                 'qtd_erros', 's1_conteudo', 's2_legais', 's3_tabelas',
                 's4_pegadinhas', 's5_confusoes', 's6_resumo']

def _validate_chapter(ch, index):
    """Valida que todas as chaves obrigatórias existem no dicionário."""
    missing = [k for k in REQUIRED_KEYS if k not in ch]
    if missing:
        raise ValueError(
            f"Capítulo #{index+1} (n={ch.get('n','?')}): chaves obrigatórias "
            f"faltando: {', '.join(missing)}. Verifique o dicionário de dados."
        )


# ─── Validação HTML pós-geração ───────────────────────────────────────────────

def _validate_html(content, filepath):
    """Verifica tags HTML abertas/fechadas e problemas comuns."""
    issues = []
    for tag in ['div', 'table', 'section', 'details', 'ul', 'ol', 'p', 'span']:
        opens = len(re.findall(f'<{tag}[\\s>]', content))
        closes = content.count(f'</{tag}>')
        if opens != closes:
            issues.append(f"  AVISO <{tag}>: {opens} aberturas vs {closes} fechamentos")
    tables_no_thead = len(re.findall(r'<table[^>]*>(?!.*?<thead)', content))
    if tables_no_thead > 0:
        issues.append(f"  AVISO {tables_no_thead} tabela(s) sem <thead>")
    if issues:
        print(f"\n--- Validação HTML: {os.path.basename(filepath)} ---")
        for issue in issues:
            print(issue)
    return issues


# ─── CSS — carrega de assets/style.css ou usa fallback ────────────────────────

def _load_css():
    """Carrega CSS de assets/style.css relativo ao script, com fallback mínimo."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    css_path = os.path.join(script_dir, '..', 'assets', 'style.css')
    if os.path.exists(css_path):
        with open(css_path, 'r', encoding='utf-8') as f:
            return f.read()
    print("AVISO: assets/style.css não encontrado — usando fallback mínimo")
    return """
:root{--paper:#F9F5EC;--surface:#FFFDF7;--ink:#2A241A;--ink2:#6B6152;--rule:#E3D9C4;
--accent:#9C6B1D;--navy:#243B63;--red:#A93F2E;--green:#3E7A4E;}
*{margin:0;padding:0;box-sizing:border-box;}
body{font-family:Georgia,serif;background:var(--paper);color:var(--ink);padding:32px 20px;max-width:780px;margin:0 auto;line-height:1.75;}
h1{text-align:center;color:var(--ink);}
strong{color:var(--accent);}
""".strip()


CSS = _load_css()


# ─── JS ───────────────────────────────────────────────────────────────────────

JS = r"""
function eA(){document.querySelectorAll('details.ch-body').forEach(d=>d.open=true)}
function cA(){document.querySelectorAll('details.ch-body').forEach(d=>d.open=false)}
function fQ(v){const s=v.toLowerCase();document.querySelectorAll('.chapter-card').forEach(c=>{c.style.display=c.textContent.toLowerCase().includes(s)?'':'none'})}
function tT(){document.body.classList.toggle('dark');document.getElementById('tb').textContent=document.body.classList.contains('dark')?'☀️ Papel':'🌙 Noturno'}
window.addEventListener('scroll',()=>{const h=document.documentElement;document.getElementById('prog').style.width=((h.scrollTop/(h.scrollHeight-h.clientHeight))*100)+'%'});
document.querySelectorAll('.rev-cb').forEach(cb=>{cb.addEventListener('change',function(){this.closest('.chapter-card').classList.toggle('reviewed',this.checked)})});
""".strip()


DEFAULT_S2_LABEL = "⚖️ Dispositivos Legais"

GRAVIDADE_ICON = {"g-alta": "🔴", "g-media": "🟠", "g-baixa": "🟢"}


# ─── Gerador de capítulo (6 seções) ──────────────────────────────────────────

def gen_chapter(ch):
    """Gera HTML de um capítulo com as 6 seções obrigatórias (aberto por padrão)."""
    n = ch['n']
    s2_label = ch.get('s2_label') or DEFAULT_S2_LABEL

    # S2 — Dispositivos Legais / Fundamentos Técnicos (tolerante a None e [])
    legais_html = ""
    legais_raw = ch.get('s2_legais') or []
    if legais_raw:
        for titulo, transcricao in legais_raw:
            legais_html += f'<div class="legal"><div class="legal-title">{titulo}</div>{transcricao}</div>\n'
    else:
        legais_html = ('<p style="color:var(--ink2);font-size:0.92rem;font-style:italic">'
                       'Não há dispositivos legais ou referências normativas específicas '
                       'para este tema.</p>')

    icon = GRAVIDADE_ICON.get(ch['gravidade'], '')
    return f'''
<article class="chapter-card" id="cap{n}">
  <header class="ch-header">
    <span class="ch-num">{n}</span>
    <span class="ch-title">{ch['title']}</span>
    <span class="badge {ch['gravidade']}">{icon} {ch['gravidade_lbl']}</span>
  </header>
  <div class="ch-meta">
    <span>📂 {ch['tema']}</span>
    <span>✏️ {ch['qtd_erros']} erro(s) na origem deste capítulo</span>
  </div>
  <details class="ch-body" open>
    <summary>Recolher capítulo</summary>
    <section class="sec-s1"><h4>📖 O que você precisa saber</h4>
      <div class="conteudo-box">{ch['s1_conteudo']}</div>
    </section>
    <section class="sec-s2"><h4>{s2_label}</h4>{legais_html}</section>
    <section class="sec-s3"><h4>📊 Tabela(s) Comparativa(s)</h4><div class="compilado-box">{ch['s3_tabelas']}</div></section>
    <section class="sec-s4"><h4>⚠️ Pegadinhas da Banca</h4><div class="dicas-box">{ch['s4_pegadinhas']}</div></section>
    <section class="sec-s5"><h4>🔄 Pontos de Confusão</h4><div class="confuse-box">{ch['s5_confusoes']}</div></section>
    <section class="sec-s6"><h4>📌 Resumo do Capítulo</h4><div class="resumo-box"><ul>{ch['s6_resumo']}</ul></div></section>
  </details>
  <div class="rev-check"><label><input type="checkbox" class="rev-cb"> Capítulo revisado</label></div>
</article>'''


def gen_sumario(capitulos, has_diagnostico=False, has_arsenal=False):
    """Gera sumário editorial com pontilhado, como índice de livro impresso."""
    items = []
    if has_diagnostico:
        items.append('<li class="toc-extra"><a href="#diagnostico">'
                     '<span class="toc-num">✦</span><span>Diagnóstico Inicial — Seus Pontos de Atenção</span>'
                     '<span class="toc-dots"></span></a></li>')
    for ch in capitulos:
        icon = GRAVIDADE_ICON.get(ch['gravidade'], '')
        items.append(
            f'<li><a href="#cap{ch["n"]}">'
            f'<span class="toc-num">{ch["n"]}</span><span>{ch["title"]}</span>'
            f'<span class="toc-dots"></span><span class="toc-badge">{icon}</span></a></li>'
        )
    if has_arsenal:
        items.append('<li class="toc-extra"><a href="#arsenal">'
                     '<span class="toc-num">✦</span><span>Arsenal Anti-Banca — Revisão Consolidada</span>'
                     '<span class="toc-dots"></span></a></li>')
    return f'<nav class="sumario"><h2>Sumário</h2><ol>{"".join(items)}</ol></nav>'


def gen_diagnostico(diag):
    """Gera bloco de Diagnóstico Inicial (sem banca/ano e sem ordem alternativa de leitura)."""
    return f'''
<div class="special-block" id="diagnostico">
<h2>🩺 Diagnóstico Inicial — Seus Pontos de Atenção</h2>
<h3>Mapa de Temas e Fragilidades</h3>
{diag['mapa_temas']}
<h3>🎯 Assuntos Prioritários</h3>
{diag['top_atencao']}
</div>'''


def gen_arsenal(arsenal):
    """Gera bloco Arsenal Anti-Banca."""
    return f'''
<div class="arsenal-block" id="arsenal">
<h2>🛡️ Arsenal Anti-Banca — Revisão Consolidada</h2>
<div class="arsenal-section">
<h3>📊 Tabelas Comparativas Consolidadas</h3>
{arsenal['tabelas_consolidadas']}
</div>
<div class="arsenal-section">
<h3>⚠️ Pegadinhas por Tema</h3>
{arsenal['pegadinhas_consolidadas']}
</div>
<div class="arsenal-section">
<h3>🔄 Confusões Consolidadas entre Temas</h3>
{arsenal['confusoes_consolidadas']}
</div>
</div>'''


def _gen_part_nav(num_parts, current_part, slug):
    """Gera barra de navegação entre partes do livro."""
    if num_parts <= 1:
        return ""
    links = []
    for i in range(1, num_parts + 1):
        if i == current_part:
            links.append(f'<span class="current">Parte {i}</span>')
        else:
            filename = f"livro-{slug}-parte-{i}.html"
            links.append(f'<a href="{filename}">Parte {i}</a>')
    return f'<div class="part-nav">{"".join(links)}</div>'


def gen_page(capitulos, title, subtitle, badges_html, part_label="",
             diagnostico=None, arsenal=None, part_nav_html="", eyebrow="Livro Didático de Erros"):
    """Gera uma página HTML completa."""
    body = "\n".join(gen_chapter(ch) for ch in capitulos)
    sumario_html = gen_sumario(capitulos, has_diagnostico=bool(diagnostico),
                               has_arsenal=bool(arsenal))
    diag_html = gen_diagnostico(diagnostico) if diagnostico else ""
    arsenal_html = gen_arsenal(arsenal) if arsenal else ""

    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>{CSS}</style>
</head>
<body>
<div id="prog"></div>
<header class="frontis">
  <div class="frontis-eyebrow">{eyebrow}</div>
  <h1>{title}</h1>
  <p class="subtitle">{subtitle}</p>
  <div class="badges">{badges_html}</div>
</header>
<div class="toolbar">
  <button onclick="eA()">📂 Expandir tudo</button>
  <button onclick="cA()">📁 Recolher tudo</button>
  <button id="tb" onclick="tT()">🌙 Noturno</button>
  <button onclick="window.print()">🖨️ Imprimir</button>
  <input placeholder="🔍 Filtrar capítulos..." oninput="fQ(this.value)">
  {f'<span style="font-family:var(--f-ui);color:var(--ink2);font-size:0.75rem">{part_label}</span>' if part_label else ''}
</div>
{part_nav_html}
{sumario_html}
{diag_html}
{body}
{arsenal_html}
<footer>
  Livro Didático de Erros · Edição Editorial (v3) · 6 seções por capítulo · Gerado por livro-didatico-erros
</footer>
<script>{JS}</script>
</body></html>'''


# ─── Distribuição equilibrada de capítulos ────────────────────────────────────

def _balanced_chunks(items, max_per_chunk):
    """Divide items em chunks equilibrados (diferença máxima de 1 entre chunks)."""
    total = len(items)
    num_chunks = math.ceil(total / max_per_chunk)
    base_size = total // num_chunks
    remainder = total % num_chunks
    chunks = []
    idx = 0
    for i in range(num_chunks):
        size = base_size + (1 if i < remainder else 0)
        chunks.append(items[idx:idx + size])
        idx += size
    return chunks


# ─── Gerador de modelo de validação ──────────────────────────────────────────

def generate_modelo(capitulo, output_dir, livro_title="Modelo de Validação",
                    disciplina=""):
    """Gera HTML com 1 capítulo para validação do aluno."""
    os.makedirs(output_dir, exist_ok=True)
    _validate_chapter(capitulo, 0)

    title = f"{livro_title}"
    subtitle = f"{disciplina} · <strong>Modelo para aprovação do aluno</strong> (Cap. {capitulo['n']})"
    badges = (
        '<span class="badge-top">📐 Modelo para validação</span>'
        f'<span class="badge-top">📂 {disciplina}</span>'
        '<span class="badge-top">6 seções por capítulo</span>'
    )

    html = gen_page([capitulo], title, subtitle, badges,
                    eyebrow="Modelo de Validação")

    validation_box = '''
<div class="validation-box">
  <h2>✅ Modelo validado?</h2>
  <p>Se este formato está correto, gero todos os capítulos seguindo exatamente este padrão.</p>
  <p style="color:var(--ink2);margin-top:10px;font-size:.88rem">📖 Conteúdo · ⚖️/🛠️ Fundamentos · 📊 Tabelas · ⚠️ Pegadinhas · 🔄 Confusões · 📌 Resumo</p>
</div>
'''
    html = html.replace('<footer>', validation_box + '<footer>')

    slug = _safe_slug(disciplina)
    filename = f"livro-{slug}-modelo.html"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)

    size = os.path.getsize(filepath)
    print(f"OK Modelo: {filename} — {size:,} bytes ({size//1024} KB)")
    _validate_html(html, filepath)
    return filepath


def generate(capitulos, output_dir, livro_title="Livro Didático de Erros",
             disciplina="", temas_resumo="", diagnostico=None, arsenal=None,
             max_per_file=8):
    """
    Gera o livro completo, dividindo em arquivos se necessário.
    Inclui navegação entre partes e validação HTML + contagem de seções.
    """
    os.makedirs(output_dir, exist_ok=True)

    for i, ch in enumerate(capitulos):
        _validate_chapter(ch, i)

    total = len(capitulos)
    chunks = _balanced_chunks(capitulos, max_per_file)
    num_parts = len(chunks)
    files = []
    slug = _safe_slug(disciplina)

    for i, chunk in enumerate(chunks):
        part = i + 1
        first_ch, last_ch = chunk[0]['n'], chunk[-1]['n']
        range_label = f"Cap. {first_ch}-{last_ch}"

        part_nav_html = _gen_part_nav(num_parts, part, slug)

        if num_parts > 1:
            title = f"{livro_title} — Parte {part}/{num_parts}"
            subtitle = f"{disciplina} · <strong>Parte {part}/{num_parts}</strong> ({range_label})"
            part_label = f"Parte {part}/{num_parts}"
            filename = f"livro-{slug}-parte-{part}.html"
            inc_diag = diagnostico if part == 1 else None
            inc_arsenal = arsenal if part == num_parts else None
        else:
            title = livro_title
            subtitle = f"{disciplina} · {temas_resumo}" if temas_resumo else disciplina
            part_label = ""
            filename = f"livro-{slug}.html"
            inc_diag = diagnostico
            inc_arsenal = arsenal
            part_nav_html = ""

        badges = (
            f'<span class="badge-top">📖 {len(chunk)} Capítulos ({range_label})</span>'
            f'<span class="badge-top">📂 {disciplina}</span>'
            '<span class="badge-top">6 seções/capítulo</span>'
        )

        html = gen_page(chunk, title, subtitle, badges, part_label,
                        diagnostico=inc_diag, arsenal=inc_arsenal,
                        part_nav_html=part_nav_html)

        filepath = os.path.join(output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html)
        size = os.path.getsize(filepath)
        files.append((filepath, size))
        print(f"OK {filename}: {size:,} bytes ({size//1024} KB) — {len(chunk)} capítulos")

    # --- Validação ---
    print(f"\n--- Validação ---")
    total_size = sum(s for _, s in files)
    print(f"Total: {total_size:,} bytes ({total_size//1024} KB)")
    print(f"Média por capítulo: {total_size//total:,} bytes")

    # Contagem por classe CSS (independe do rótulo textual do S2)
    expected_sections = [(f'class="sec-s{i}"', f'S{i}') for i in range(1, 7)]

    all_valid = True
    for fp, _ in files:
        content = open(fp, encoding='utf-8').read()
        cc = content.count('class="chapter-card"')
        for marker, label in expected_sections:
            c = content.count(marker)
            if c != cc:
                print(f"  AVISO {label} = {c}, esperado {cc} em {os.path.basename(fp)}")
                all_valid = False
        _validate_html(content, fp)

    if all_valid:
        print("OK Todas as 6 seções presentes em todos os capítulos!")

    print(f"\nOK {len(files)} arquivo(s) gerado(s) em {output_dir}/")
    return [f for f, _ in files]


if __name__ == "__main__":
    print("Importe e use: from generate_livro import generate, generate_modelo, sanitize_legal_text")
