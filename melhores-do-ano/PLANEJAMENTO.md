# Melhores do Ano 2026 · Edição Vereadores (Folha de Bel)

Prêmio de votação popular para escolher o **Vereador do Ano de Belford Roxo**.
25 vereadores na disputa, mata-mata com enquetes nos stories.

## Regras
- **Todo dia às 21h** os duelos do dia entram nos stories da @folhadebel.
- Cada duelo = **1 story com enquete** entre dois vereadores, aberta por **24 horas**.
- Quem tiver mais votos avança. O resultado de cada dia sai às 21h do dia seguinte, junto com os novos duelos.
- 1ª etapa (já feita): votação no post do feed. Os 7 mais votados passaram **direto para as oitavas**.

## Calendário (dez/2026)
| Data | Dia | Fase | Duelos no dia |
|---|---|---|---|
| 1/12 | ter | Preliminar | 5 (P1 a P5) |
| 2/12 | qua | Preliminar | 4 (P6 a P9) |
| 3/12 | qui | Oitavas | 4 (O1 a O4) |
| 4/12 | sex | Oitavas | 4 (O5 a O8) |
| 5/12 | sáb | Quartas | 2 (Q1, Q2) |
| 6/12 | dom | Quartas | 2 (Q3, Q4) |
| 7/12 | seg | Semifinal | 1 (S1) |
| 8/12 | ter | Semifinal | 1 (S2) |
| 9/12 | qua | Final | 1 |
| 10/12 | qui | **Resultado às 21h** | — |

Total: 24 duelos em 9 dias.

## Os 7 classificados direto (cabeças de chave nas oitavas)
Telminho · Sidney Canella · Ribeiro · Regina do Valtinho · Dudino Meneses · André Feijão · Igo Menezes

## Os 18 da fase preliminar
Alex Abençoado · Amigo Binho · Anjinho (Angelo Ramos) · Armandinho Penélis · Filippe Jesus ·
Henrique Farofa · Julio Piu · Juninho do Pica-Pau · Marcelo Irineu · Marcio Franco ·
Markinho Gandra · Matheus Igual a Você · Nuna · Rodrigo com a Força do Povo · Rodrigo Gomes ·
Teixeira do Carvão · Tuninho Medeiros · Vitor do Gelo

> Marcio Franco está no lugar de **Dudu Canella** (afastado; Marcio é o suplente em exercício).

## Chaveamento
**Preliminar (P1 a P9):** os 18 formam 9 duelos. **Definidos por sorteio em 1/12/2026** (lista dos 18 em ordem alfabética embaralhada com
`random.seed(322002)` no Python, reproduzível). Preencher o vencedor quando sair:

| Duelo | Dia | Vereador A | Vereador B | Vencedor |
|---|---|---|---|---|
| P1 | 1/12 | Armandinho Penélis | Marcio Franco | |
| P2 | 1/12 | Tuninho Medeiros | Julio Piu | |
| P3 | 1/12 | Amigo Binho | Rodrigo com a Força do Povo | |
| P4 | 1/12 | Alex Abençoado | Anjinho (Angelo Ramos) | |
| P5 | 1/12 | Rodrigo Gomes | Marcelo Irineu | |
| P6 | 2/12 | Matheus Igual a Você | Nuna | |
| P7 | 2/12 | Teixeira do Carvão | Vitor do Gelo | |
| P8 | 2/12 | Filippe Jesus | Markinho Gandra | |
| P9 | 2/12 | Juninho do Pica-Pau | Henrique Farofa | |

**Oitavas (proposta, confirmar):** cada classificado direto enfrenta um vencedor da preliminar.
Os dois vencedores restantes se enfrentam entre si.

| Duelo | Dia | Confronto |
|---|---|---|
| O1 | 3/12 | Telminho x vencedor P1 |
| O2 | 3/12 | Sidney Canella x vencedor P2 |
| O3 | 3/12 | Ribeiro x vencedor P3 |
| O4 | 3/12 | Regina do Valtinho x vencedor P4 |
| O5 | 4/12 | Dudino Meneses x vencedor P5 |
| O6 | 4/12 | André Feijão x vencedor P6 |
| O7 | 4/12 | Igo Menezes x vencedor P7 |
| O8 | 4/12 | vencedor P8 x vencedor P9 |

**Quartas:** Q1 = O1 x O2 · Q2 = O3 x O4 (5/12) · Q3 = O5 x O6 · Q4 = O7 x O8 (6/12)
**Semifinal:** S1 = Q1 x Q2 (7/12) · S2 = Q3 x Q4 (8/12)
**Final:** S1 x S2 (9/12) · campeão revelado em 10/12, às 21h

## Rotina diária sugerida
1. **Feed (chamada):** post agendado no dia, antes das 21h, chamando para os duelos nos stories.
2. **21h · stories:** 1 story por duelo, com enquete (24h). Enquete e contagem regressiva só podem
   ser colocadas pelo app (o mLabs/API não publica figurinha interativa).
3. **21h do dia seguinte:** story com os resultados + novos duelos. Atualizar a tabela acima.

## Pendências (decidir)
- Confirmar o cruzamento das oitavas proposto acima.
- Regra de empate na enquete (ex.: vence quem estava à frente às 20h59, ou desempate por votos no feed).

## Nomes (grafia oficial)
Usar: **Dudino Meneses** (não "Dudinho"), **Sidney Canella** (dois L), **Igo Menezes** (sem R), **Telminho**.

## Instagram dos vereadores (confirmados no mLabs)
| Vereador | @ |
|---|---|
| Telminho | vereadortelminho |
| Sidney Canella | sidneycanellaa |
| Ribeiro | vereador.ribeiro.oficial |
| Regina do Valtinho | vereadorareginadovaltinho |
| Dudino Meneses | ver.dudinomeneses |
| André Feijão | ver.andrefeijao |
| Igo Menezes | vereadorigomenezes |
| Alex Abençoado | ver.alexabencoado |
| Amigo Binho | vereadoramigobinho |
| Armandinho Penélis | armandinhopenelis |
| Filippe Jesus | filippejesus |
| Henrique Farofa | henriquefarofa_ |
| Juninho do Pica-Pau | ver.juninhodopicapau |
| Marcio Franco | ver.marciofranco |
| Nuna | vereadornuna |
| Rodrigo com a Força do Povo | ver.rodrigocomaforcadopovo |
| Rodrigo Gomes | ver.rodrigogomes |
| Teixeira do Carvão | teixeira.docarvao |
| Tuninho Medeiros | vereadortuninho.medeiros |
| Vitor do Gelo | vereador_vitordogelo |
| Anjinho, Julio Piu, Marcelo Irineu, Markinho Gandra, Matheus Igual a Você | **a levantar** |

Marcação no Instagram via mLabs: até 20 pessoas por post (people-tag), só no Instagram.

## O que já foi publicado / produzido
- Stories 1 a 3 (abertura, 7 classificados, fases): publicados. `stories/melhores-do-ano/01..03`
- Reels de abertura (66 s, narração Gemini voz Fenrir): agendado no mLabs em 1/12 às 17h22
  (Instagram com 20 marcações, Facebook e TikTok). `videos/melhores-do-ano/reels-melhores-do-ano-v2.mp4`
- Capa do reels: `videos/melhores-do-ano/capa-reels.jpg`
- Story "Começa hoje às 21h" com os 25 vereadores e espaço para contagem e enquete:
  `stories/melhores-do-ano/05-comeca-hoje-25-vereadores.jpg` (e versão `-guias`)

## Materiais
- Fotos oficiais dos 25 (Câmara/SAPL): `fotos/melhores-do-ano/todos/` (lista em `lista.json`)
- Recortes sem fundo dos 7 classificados: `fotos/melhores-do-ano/recorte/`
- Geradores: `tools/melhores_do_ano.py` (stories), `tools/melhores_do_ano_video.py` (reels),
  `tools/capa_reels.py` (capa), `tools/narrar.py` (narração Gemini TTS)
- Créditos: imagens aéreas ABM Drone (Praça de Heliópolis) e Altair Coutinho (vista da cidade);
  fotos dos vereadores: Câmara Municipal de Belford Roxo.
- Visual: modelo de stories da Folha (selo azul da série, tarja azul no título, "Siga @folhadebel").
