# Golden Example — Padrão de Qualidade do Dicionário de Capítulo

Este exemplo mostra o **padrão de qualidade esperado** para cada capítulo. Use como referência de calibração ao construir os dicionários de dados.

## Dicionário completo (6 seções)

```python
{
  "n": 1,
  "title": "Imunidades Tributárias — Conceito e Espécies",
  "gravidade": "g-alta",       # g-alta | g-media | g-baixa
  "gravidade_lbl": "🔴 Muitos erros",
  "tema": "Direito Tributário — Imunidades",
  "qtd_erros": 5,

  "s1_conteudo": """<p>As <strong>imunidades tributárias</strong> são limitações
    constitucionais ao poder de tributar...</p>
    <p>Diferem das <strong>isenções</strong> porque...</p>
    <p>As espécies de imunidade previstas na CF/88 são...</p>
    <p>🧠 <strong>Mnemônico "RILCEP"</strong>: Recíproca, Imprensa (livros),
    Lítúrgica (templos), Cultural (partidos/sindicatos/educação),
    Entidades beneficentes, Fonogramas.</p>""",

  "s2_legais": [
    ("📘 Art. 150, VI, CF/88",
     '<p><em>"Sem prejuízo de outras garantias... é vedado... instituir '
     '<mark>impostos</mark> sobre: a) <mark>patrimônio, renda ou serviços</mark>, '
     'uns dos outros..."</em></p>'
     '<div class="explicacao">A imunidade recíproca impede que os entes '
     'federativos cobrem impostos entre si...</div>'),
  ],

  "s3_tabelas": '<table class="comp"><thead><tr><th>Aspecto</th>'
    '<th>Imunidade</th><th>Isenção</th></tr></thead><tbody>'
    '<tr><td>Sede normativa</td><td>CF</td><td>Lei</td></tr>'
    '<tr><td>Alcance</td><td>Impede competência</td><td>Dispensa pagamento</td></tr>'
    '<tr><td>Revogação</td><td>Cláusula pétrea</td><td>Lei pode revogar</td></tr>'
    '</tbody></table>',

  "s4_pegadinhas": '<div class="dica-item">💡 <strong>Pegadinha:</strong> '
    'A banca troca "imunidade" por "isenção" e vice-versa...</div>'
    '<div class="dica-item">💡 <strong>Pegadinha:</strong> '
    '"Imunidade abrange TODOS os tributos" — ERRADO, apenas impostos '
    '(salvo exceções como contribuições de entidades beneficentes).</div>'
    '<div class="dica-item">💡 <strong>Pegadinha:</strong> '
    'EP e SEM: só têm imunidade recíproca se prestam serviço público '
    'exclusivo, sem contraprestação.</div>',

  "s5_confusoes": '<div class="confuse-item"><span class="wrong-label">'
    '❌ Confusão:</span> "Imunidade = isenção"<br>'
    '→ <span class="right-label">✅ Correto:</span> Institutos distintos. '
    'Imunidade = CF, Isenção = lei.</div>'
    '<table class="confuse-comp"><thead><tr><th>Parece</th><th>É</th></tr></thead>'
    '<tbody><tr><td>Imunidade genérica</td><td>Só impostos (regra geral)</td></tr>'
    '<tr><td>EP sempre imune</td><td>Só se serviço público exclusivo</td></tr>'
    '</tbody></table>',

  "s6_resumo": '<li>📌 Imunidade = CF, Isenção = lei</li>'
    '<li>📌 Art. 150, VI = apenas impostos (regra)</li>'
    '<li>📌 Recíproca: autarquias e fundações incluídas</li>'
    '<li>📌 EP/SEM: só serviço público exclusivo</li>'
    '<li>📌 🧠 RILCEP para memorizar as espécies</li>',
}
```

## Variante para temas de TI (sem dispositivos legais)

Para temas técnicos, troque o rótulo do S2 e use fontes canônicas reais:

```python
{
  # ... demais chaves iguais ...
  "s2_label": "🛠️ Fundamentos Técnicos e Referências",
  "s2_legais": [
    ("📘 DAMA-DMBOK 2 — Governança de Dados (definição)",
     '<p><em>"Governança de Dados é o exercício de <mark>autoridade</mark> e '
     '<mark>controle</mark> (planejamento, monitoramento e execução) sobre a '
     '<mark>gestão de ativos de dados</mark>."</em></p>'
     '<div class="explicacao">Governança define QUEM decide e COMO se decide '
     'sobre os dados — não executa a gestão, direciona e fiscaliza.</div>'),
  ],
}
```

## Campos obrigatórios

| Campo | Tipo | Descrição |
|---|---|---|
| `n` | int | Número do capítulo (1, 2, 3...) |
| `title` | str | Título do capítulo |
| `gravidade` | str | `"g-alta"` \| `"g-media"` \| `"g-baixa"` |
| `gravidade_lbl` | str | `"🔴 Muitos erros"` \| `"🟠 Alguns erros"` \| `"🟢 Poucos erros"` |
| `tema` | str | Ex: "Direito Tributário — Imunidades" |
| `qtd_erros` | int | Quantidade de erros nesse tema |
| `s1_conteudo` | str | HTML da S1 (📖) |
| `s2_legais` | list | Lista de tuplas `("título", "HTML")`; para TI, fundamentos canônicos |
| `s2_label` | str | (opcional) Rótulo do S2 — default `"⚖️ Dispositivos Legais"` |
| `s3_tabelas` | str | HTML da S3 (📊) |
| `s4_pegadinhas` | str | HTML da S4 (⚠️) |
| `s5_confusoes` | str | HTML da S5 (🔄) |
| `s6_resumo` | str | HTML da S6 (📌) — itens `<li>` |
