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
| P1 | 1/12 | Armandinho Penélis | Marcio Franco | **Marcio Franco** |
| P2 | 1/12 | Tuninho Medeiros | Julio Piu | **Julio Piu** |
| P3 | 1/12 | Amigo Binho | Rodrigo com a Força do Povo | **Amigo Binho** |
| P4 | 1/12 | Alex Abençoado | Anjinho (Angelo Ramos) | **Alex Abençoado** |
| P5 | 1/12 | Rodrigo Gomes | Marcelo Irineu | **Marcelo Irineu** |
| P6 | 2/12 | Matheus Igual a Você | Nuna | **Nuna** |
| P7 | 2/12 | Teixeira do Carvão | Vitor do Gelo | **Teixeira do Carvão** |
| P8 | 2/12 | Filippe Jesus | Markinho Gandra | **Markinho Gandra** |
| P9 | 2/12 | Juninho do Pica-Pau | Henrique Farofa | **Juninho do Pica-Pau** |

**Oitavas (confirmado em 3/12):** cada classificado direto enfrenta um vencedor da preliminar.
Os dois vencedores restantes se enfrentam entre si.

| Duelo | Dia | Confronto |
|---|---|---|
| O1 | 3/12 | Telminho x Marcio Franco |
| O2 | 3/12 | Sidney Canella x Julio Piu |
| O3 | 3/12 | Ribeiro x Amigo Binho |
| O4 | 3/12 | Regina do Valtinho x Alex Abençoado |
| O5 | 4/12 | Dudino Meneses x Marcelo Irineu |
| O6 | 4/12 | André Feijão x Nuna |
| O7 | 4/12 | Igo Menezes x Teixeira do Carvão |
| O8 | 4/12 | Markinho Gandra x Juninho do Pica-Pau |

**Quartas:** Q1 = O1 x O2 · Q2 = O3 x O4 (5/12) · Q3 = O5 x O6 · Q4 = O7 x O8 (6/12)
**Semifinal:** S1 = Q1 x Q2 (7/12) · S2 = Q3 x Q4 (8/12)
**Final:** S1 x S2 (9/12) · campeão revelado em 10/12, às 21h

## Rotina diária sugerida
1. **Feed (chamada):** post agendado no dia, antes das 21h, chamando para os duelos nos stories.
2. **21h · stories:** 1 story por duelo, com enquete (24h). Enquete e contagem regressiva só podem
   ser colocadas pelo app (o mLabs/API não publica figurinha interativa).
3. **21h do dia seguinte:** story com os resultados + novos duelos. Atualizar a tabela acima.

## Pendências (decidir)
- Regra de empate na enquete (ex.: vence quem estava à frente às 20h59, ou desempate por votos no feed).
  **Decidir antes do resultado de 2/12 às 21h.**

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
- **1/12 · duelos P1 a P5 (versão aprovada: retratos por IA, final `-ia`):**
  - Stories (1080x1920): `stories/melhores-do-ano/duelos/p1-ia.jpg` .. `p5-ia.jpg` (e `-ia-guias`)
  - Cards de feed (1080x1350): `cards/melhores-do-ano/p1-ia.jpg` .. `p5-ia.jpg`
  - Versões antigas (fotos da Câmara / fotos reais do Instagram) ficaram ao lado, sem `-ia`.
  - Feed: os 5 cards `-ia` agendados no mLabs para 1/12 às 21h (Instagram + Facebook), um post por
    duelo, legenda com o @ dos dois vereadores (quando conhecido), "Imagens ilustrativas criadas com
    inteligência artificial" e rótulo de IA ligado no Instagram. Modelo de legenda: abre com
    "A ou B: quem é o vereador mais atuante de 2026?", explica enquete de 24h, cabeça de chave,
    horário do resultado e fecha com "Vote agora nos stories da @folhadebel" + #BelfordRoxo
    #MelhoresDoAno #VereadorDoAno #Baixada.

## Materiais
- Fotos oficiais dos 25 (Câmara/SAPL): `fotos/melhores-do-ano/todos/` (lista em `lista.json`)
- Recortes sem fundo dos 7 classificados: `fotos/melhores-do-ano/recorte/`
- Geradores: `tools/melhores_do_ano.py` (stories), `tools/melhores_do_ano_video.py` (reels),
  `tools/capa_reels.py` (capa), `tools/narrar.py` (narração Gemini TTS)
- Créditos: imagens aéreas ABM Drone (Praça de Heliópolis) e Altair Coutinho (vista da cidade);
  fotos dos vereadores: Câmara Municipal de Belford Roxo.
- Visual: modelo de stories da Folha (selo azul da série, tarja azul no título, "Siga @folhadebel").

## Padrão visual aprovado (1/12)
- **Retrato padronizado por IA** de cada vereador: terno branco, camisa branca sem gravata, fundo de
  palco de premiação azul-marinho e dourado (holofotes, bokeh), 4:5. Prompt em
  `fotos/melhores-do-ano/ia/prompt.txt`. Modelo: `gemini-3-pro-image` (API do Gemini do ambiente).
- Gerar sempre conferindo o rosto com a foto oficial (`fotos/melhores-do-ano/todos/`). Se não parecer,
  refazer com `--oficial` (foto recente + oficial) ou `--so-oficial` (só a oficial) e `--versoes 2`.
  Foi o que resolveu Amigo Binho (`--oficial`, v2) e Marcio Franco (`--so-oficial`, v2).
- **Card de feed:** modelo estático da Folha (`tools/card_feed.py`, cópia da skill), fotos lado a lado
  enquadradas pelo rosto (mesmo tamanho e altura), degradê forte, selo "Melhores do Ano", título
  "Quem é o vereador mais atuante de 2026?", linha "A X B" (X amarelo), "Vote agora nos stories" e
  "Siga @folhadebel no Instagram".
- **Story do duelo:** "Preliminar · Melhores do Ano" (fase em branco, série em amarelo), título
  "Quem é o vereador mais atuante de 2026?" (decidido "Quem é", não "Quem foi"), os dois retratos com X amarelo,
  "Quem avança? Vote!", espaço para a enquete e rodapé "O vencedor enfrenta o cabeça de chave
  **Fulano** nas oitavas" (P8/P9: "o vencedor do P9/P8").
- Sugestão pendente de resposta: avisar "montagem ilustrativa" na legenda (retratos feitos por IA).

## Como fazer os próximos dias (passo a passo)
1. **Pedir ao usuário os resultados do dia anterior** (vencedores) e preencher a tabela do chaveamento.
2. **Fotos:** o usuário sobe as fotos dos vereadores do dia numa pasta do Google Drive e manda o link.
   Baixar com `curl -sL "https://drive.usercontent.google.com/download?id=<ID>&export=download"`
   (listar os IDs com o conector do Google Drive: `'<pasta>' in ancestors`). Os nomes vêm aleatórios:
   identificar cada um comparando com a foto oficial (cuidado com fotos de duas pessoas).
   Salvar em `fotos/melhores-do-ano/instagram/original/<slug>.jpg` (slug = nome do arquivo em `todos/`).
   A busca no Google (`tools/buscar_fotos.py`) quase não acha foto desses vereadores; Instagram e
   Facebook não abrem daqui (login).
3. **Rosto na foto original:** detectar com OpenCV Haar (`haarcascade_frontalface_default`), conferir a
   olho e gravar `[x, y, w, h]` em `fotos/melhores-do-ano/instagram/rostos.json`.
4. **Retratos IA:** `python3 tools/retrato_ia.py <slug> <slug> ...` → `fotos/melhores-do-ano/ia/<slug>.png`.
   Conferir os rostos (montar painel antes/depois). Depois detectar o rosto nos PNGs e gravar em
   `fotos/melhores-do-ano/ia/rostos.json`.
5. **Stories:** `python3 tools/melhores_do_ano_duelos.py --dia 2/12 --ia --guias`
6. **Cards de feed:** `python3 tools/melhores_do_ano_feed.py --dia 2/12 --ia`
7. Commit e push. Às 21h o usuário posta os stories e coloca a figurinha de enquete pelo app.
- Para as oitavas em diante, acrescentar os confrontos O1..O8 em `DUELOS` no
  `tools/melhores_do_ano_duelos.py` (hoje só tem P1..P9) e ajustar o texto do rodapé.
- Dependências que a sessão nova pode não ter: `pip install playwright "opencv-python-headless<5"`
  (não rodar `playwright install`; o Chromium já está em `/opt/pw-browsers`).

## Status em 1/12 (fim do dia)
- Sorteio P1–P9 feito e publicado na tabela acima.
- Prontos para 1/12: stories e cards P1–P5 (versão `-ia`). Retratos IA prontos dos 10 de 1/12.
- Dúvida: a foto de camisa rosa enviada como "Amigo Binho" pode ser de outra pessoa (na oficial ele
  tem barba grisalha). O retrato IA dele segue a foto oficial.
- Trabalho na branch `claude/jolly-hawking-66kr2l` (espelhada em `claude/bold-tesla-rgj68h`).

## Status em 2/12
- Resultados de 1/12 na tabela: Marcio Franco, Julio Piu, Amigo Binho, Alex Abençoado, Marcelo Irineu.
- Retratos IA de P6–P9 feitos **só com a foto oficial** (`--so-oficial --versoes 2`, sem foto do
  Instagram). Escolhidos: Matheus v1, Nuna v1, Teixeira v2, Vitor v1, Filippe v2, Markinho v2,
  Juninho v1, Henrique v2 (copiados para `<slug>.png`). Painéis: `fotos/melhores-do-ano/ia/_painel-2-12-a.jpg` e `-b.jpg`.
- Stories P6–P9 (`stories/melhores-do-ano/duelos/p6-ia.jpg` .. `p9-ia.jpg`, e `-guias`) e cards de feed
  (`cards/melhores-do-ano/p6-ia.jpg` .. `p9-ia.jpg`) prontos.
- Correção no gerador de stories: nome com mais de 19 letras (Matheus Igual a Você) usa fonte 30px
  numa linha só (antes quebrava e a 2ª linha ficava fora da tarja azul).
- Feed: 4 posts agendados no mLabs para 2/12 às 21h (Instagram + Facebook), mesmo modelo de legenda
  de 1/12, rótulo de IA ligado no Instagram. P8/P9: "enfrenta o vencedor do duelo entre X e Y".
- @ ainda a levantar: Matheus Igual a Você e Markinho Gandra (ficaram sem @ na legenda).
- **Reels de resultado do 1º dia** (57 s de narração, voz Fenrir): vencedores de P1–P5, duelos de hoje,
  "cadê o Telminho? cadê a Regina?" explicando os 7 cabeças de chave (arte `02-classificados` + recortes)
  e chamada para os stories. `videos/melhores-do-ano/resultado-1-12/reels-resultado.mp4`
  Capa: `videos/melhores-do-ano/resultado-1-12/capa-reels.jpg` (grade com os 5 vencedores + `tools/capa_reels.py`).
  Gerador: `python3 tools/melhores_do_ano_resultado.py --pasta <pasta>` (pasta com `narracao.wav` e
  `tempos.json`; `--quadro 2 13 40` gera só prévias). Para outro dia, trocar VENCEDORES/HOJE no topo do script.
  TTS: o Gemini tende a falar "Dudinho"; resolveu pôr no estilo "o nome 'Dudino' se pronuncia Du-DI-no,
  com N simples" e conferir o trecho com transcrição em IPA.
- Reels de resultado agendado no mLabs para 2/12 às 21h (IG Reels com 16 marcações e rótulo de IA, FB Reels, TikTok).

## Status em 3/12
- Resultados de 2/12 na tabela: Nuna, Teixeira do Carvão, Markinho Gandra, Juninho do Pica-Pau. Oitavas confirmadas.
- Regra de empate: o usuário vai decidir depois.
- Retratos IA dos 7 cabeças de chave (só foto oficial, `--so-oficial --versoes 2`). Escolhidos: Telminho v1,
  Sidney v1, Ribeiro v2, Regina v2, Dudino v1 (salvo como `dudino-meneses.png`), André v1, Igo v1.
  Painéis: `fotos/melhores-do-ano/ia/_painel-3-12-a.jpg` e `-b.jpg`.
- O1–O8 em `DUELOS` (tools/melhores_do_ano_duelos.py). Rodapé das oitavas: "O vencedor enfrenta nas quartas X ou Y".
- Prontos para 3/12: stories `stories/melhores-do-ano/duelos/o1-ia.jpg` .. `o4-ia.jpg` (e `-guias`) e cards
  `cards/melhores-do-ano/o1-ia.jpg` .. `o4-ia.jpg`. Para 4/12 basta `--dia 4/12` (retratos já prontos).
- Reels de fechamento da preliminar: `videos/melhores-do-ano/resultado-2-12/reels-resultado.mp4` (62 s) e `capa-reels.jpg`.
- Gerador do reels agora lê `roteiro.json` (cenas presas a trechos da narração); ver docstring de
  `tools/melhores_do_ano_resultado.py`. Tempos e conferência da narração: `tools/tempos_narracao.py` (com `--ipa`).
- TTS: instrução longa no estilo fez o Gemini LER as instruções. Funcionou com o estilo entre colchetes
  "[INSTRUÇÕES DE LOCUÇÃO, NÃO LEIA EM VOZ ALTA: ...] Leia em voz alta apenas o texto a seguir".
- Feed O1–O4 agendado no mLabs para 3/12 às 21h (Instagram + Facebook, rótulo de IA no Instagram); legenda: 'enfrenta quem vencer o duelo entre X e Y' nas quartas, resultado sexta (4) às 21h.
- Reels de fechamento da preliminar agendado no mLabs para 3/12 às 21h (IG Reels 372907496, FB Reels 372907497, TikTok 372907498), rótulo de IA e marcação de 13 vereadores. Capa a trocar manualmente no mLabs.

## Status em 4/12
- Resultados de 3/12: O2 Sidney Canella, O3 Ribeiro, O4 Regina do Valtinho. O1 Telminho, por 385 a 376 (9 votos de diferença, placar final; story com 4.463 visualizações).
- Quartas (5/12): Q1 = Telminho x Sidney Canella · Q2 = Ribeiro x Regina do Valtinho.
- Stories O5–O8 gerados; feed O5–O8 foi agendado para 4/12 às 21h (IG + FB) e depois retirado a pedido (duelos vão abrir mais tarde; reagendar quando houver horário), legenda com aviso "só valem os votos de quem segue a @folhadebel".
- Reels de resultado em duas versões: `videos/melhores-do-ano/resultado-3-12-telminho/` e `resultado-3-12-marcio/` (narração, tempos, roteiro, vídeo, capa). Usar a versão do vencedor do O1.
- Story de aviso `stories/melhores-do-ano/06-aviso-so-seguidores.jpg` (regra nova: só votos de seguidores).
- Story em vídeo 'duelos de hoje mais tarde' (+6 mil visualizações e votos, O1 acirrado): `videos/melhores-do-ano/aviso-mais-tarde-4-12/`.
- Card de feed do resultado do O1 (prints da enquete e das visualizações): `cards/melhores-do-ano/resultados/o1-telminho-9-votos.jpg`. Reels do dia 3: usar a versão Telminho.
- Card do resultado do O1 agendado no mLabs para 4/12 às 21h10 (IG 373123809, FB 373123810).
- Feed O5–O8 reagendado para 4/12 às 21h12 (IG 373123909/920/933/953, FB 373123910/921/934/954).
- Reels do dia 3 (versão Telminho) agendado para 4/12 às 21h15 (IG Reels 373124378, FB Reels 373124379, TikTok 373124380). Capa a trocar no mLabs.

## Status em 5/12 (sábado)
- Resultados de 4/12: O5 Dudino Meneses, O6 André Feijão, O7 Igo Menezes, O8 Juninho do Pica-Pau.
- **Os 4 duelos das quartas entraram juntos hoje (5/12):** Q1 Telminho x Sidney Canella · Q2 Ribeiro x Regina do Valtinho · Q3 Dudino Meneses x André Feijão · Q4 Igo Menezes x Juninho do Pica-Pau. Resultado domingo (6) às 21h.
- Semifinal: S1 = Q1 x Q2 · S2 = Q3 x Q4. Datas a confirmar (as quartas foram adiantadas em um dia).
- Q1–Q4 em `DUELOS`; rodapé das quartas: "O vencedor enfrenta na semifinal X ou Y".
- Feed Q1–Q4 agendado para 5/12 às 21h08 (IG 373182603/605/636/654, FB 373182604/606/638/655).
- Reels de fim das oitavas: `videos/melhores-do-ano/resultado-4-12/` (44 s, capa 'Fim das oitavas: definidos os 8 das quartas').
- Reels de fim das oitavas agendado para 5/12 às 21h11 no Instagram Reels (373182823) e Facebook Reels (373182824). TikTok ficou de fora: o mLabs diz que a conta tiktok_business não está conectada.
- Parcial das quartas às 23h de 5/12 (Q1 323x389, Q2 247x299, Q3 199x215, Q4 119x161): `stories/melhores-do-ano/parciais/`, gerador `tools/melhores_do_ano_parcial.py`. Nova parcial 6/12 às 11h.

### Parcial 6/12 11h30 (quartas)
Q1 Telminho 497 x 616 Sidney Canella (45/55) · Q2 Ribeiro 507 x 465 Regina do Valtinho (52/48) ·
Q3 Dudino Meneses 320 x 348 André Feijão (48/52) · Q4 Igo Menezes 185 x 291 Juninho do Pica-Pau (39/61).
Vídeo: `videos/melhores-do-ano/parcial-6-12-11h30/story-parcial-11h30.mp4`; estático: `stories/melhores-do-ano/parciais/parcial-quartas-6-12-11h30.jpg`.
Vídeo refeito com tela de aviso (`stories/melhores-do-ano/08-aviso-votacao-em-analise.jpg`): votação em análise, votos fake/não seguidores anulados. **Última parcial hoje às 17h**, resultado oficial às 21h.

### Última parcial 6/12 17h30 (quartas)
Q1 Telminho 558 x 735 Sidney Canella (43/57) · Q2 Ribeiro 665 x 608 Regina do Valtinho (52/48) ·
Q3 Dudino Meneses 556 x 419 André Feijão (57/43, virada) · Q4 Igo Menezes 220 x 354 Juninho do Pica-Pau (38/62).
Vídeo: `videos/melhores-do-ano/parcial-6-12-17h30/story-parcial-17h30.mp4`. Veo não está disponível na chave do Gemini (Gemini Omni gera vídeo, mas bloqueia pessoa realista).

## Status em 6/12 (domingo)
- Resultados das quartas: Q1 Sidney Canella, Q2 Ribeiro, Q3 Dudino Meneses (virou à tarde), Q4 Juninho do Pica-Pau.
- **Semifinal, um duelo por dia:** S1 Sidney Canella x Ribeiro entra hoje (6/12), resultado 7/12 às 21h. S2 Dudino Meneses x Juninho do Pica-Pau entra 7/12, resultado 8/12 às 21h. Final: data a confirmar.
- S1 e S2 em `DUELOS`. Story `stories/melhores-do-ano/duelos/s1-ia.jpg`, card `cards/melhores-do-ano/s1-ia.jpg`.
- Reels de fim das quartas: `videos/melhores-do-ano/resultado-6-12/` (capa 'Fim das quartas: definidos os 4 semifinalistas').
- Agendados para 6/12 às 21h17: feed S1 (IG 373228790, FB 373228791) e reels de fim das quartas (IG Reels 373228798, FB Reels 373228799). TikTok segue desconectado.

## Status em 7/12 (segunda)
- **S1: Ribeiro venceu Sidney Canella de virada e é o primeiro finalista.** Trajetória: cabeça de chave → O3 x Amigo Binho → Q2 x Regina do Valtinho → S1 x Sidney Canella.
- S2 Dudino Meneses x Juninho do Pica-Pau entra hoje (7/12); o vencedor enfrenta Ribeiro na final. Resultado 8/12 às 21h. Data da final: a confirmar.
- Story `stories/melhores-do-ano/duelos/s2-ia.jpg`, card `cards/melhores-do-ano/s2-ia.jpg`, reels `videos/melhores-do-ano/resultado-7-12/` (capa 'Ribeiro é o primeiro finalista').
- Agendados para 7/12 às 21h20: feed S2 (IG 373440538, FB 373440539) e reels 'Ribeiro primeiro finalista' (IG Reels 373440556, FB Reels 373440557).

## Status em 8/12 (terça) · GRANDE FINAL
- **S2: Dudino Meneses venceu Juninho do Pica-Pau e é o segundo finalista.** Trajetória: cabeça de chave → O5 x Marcelo Irineu → Q3 x André Feijão (de virada) → S2 x Juninho do Pica-Pau.
- **Final (F1): Ribeiro x Dudino Meneses**, enquete aberta hoje (8/12), campeão revelado 9/12 às 21h.
- `F1` em `DUELOS` (fase "Grande final"; story com "Quem é o campeão? Vote!" e "O vencedor é o Vereador do Ano 2026"; card com tag "Grande final · Melhores do Ano").
- Story `stories/melhores-do-ano/duelos/f1-ia.jpg`, card `cards/melhores-do-ano/f1-ia.jpg`, reels `videos/melhores-do-ano/resultado-8-12/` (capa 'Ribeiro x Dudino Meneses: a grande final').
- Agendados para 8/12 às 21h27: feed F1 (IG 373623467, FB 373623468) e reels da grande final (IG Reels 373623494, FB Reels 373623495).

## Status em 9/12 (quarta) · CAMPEÃO
- **Ribeiro venceu Dudino Meneses na final e é o Vereador do Ano 2026.** Trajetória: cabeça de chave → O3 Amigo Binho → Q2 Regina do Valtinho → S1 Sidney Canella (de virada) → F1 Dudino Meneses.
- Arte do campeão com troféu (Gemini, versão A): `fotos/melhores-do-ano/campeao/ribeiro-campeao-a.png` (B e C e o painel na mesma pasta).
- Card `cards/melhores-do-ano/campeao-ribeiro.jpg`, story `stories/melhores-do-ano/campeao-ribeiro.jpg` (gerador `tools/melhores_do_ano_campeao.py`), reels `videos/melhores-do-ano/campeao-9-12/` (anuncia entrevista exclusiva do campeão com a Folha; capa 'Ribeiro é o Vereador do Ano de 2026').
- Pronúncia: Belford Roxo = 'Belfôr Roxo' (O fechado). Na narração, escrever 'Belfôr Roxo' no texto e reforçar no estilo.
- Agendados para 9/12 às 21h30: card do campeão (IG 373815416, FB 373815417) e reels do campeão (IG Reels 373815419, FB Reels 373815420). Capa enviada no agendamento (videoObjects.imageId), mas o mLabs não confirma a capa na leitura.

### 9/12 · Post de marca (21h40)
- Carrossel: capa no layout do card (arte IA de Belford Roxo à noite, `fotos/marca/arte-br-1.png`), "+6 mil seguidores em 72h", "+15 mil interações nos stories", "Obrigado, Belford Roxo".
- Arquivos em `cards/marca/2026-12-09/` (script `tools/carrossel_marca.py`).
- Agendado 21h40: IG 373815790, FB 373815791.

## Próxima edição: Secretário(a) do Ano
- Votação popular começa segunda, 14/12, nos stories.
- Anúncio (card cadeira vazia, `cards/melhores-do-ano/secretario/anuncio-2.jpg`, arte IA `fotos/marca/secretario-2.png`) agendado 9/12 22h: IG 373815915, FB 373815916.

### 9/12 · Placar da final
- Final: **Ribeiro 1.106 votos (56%) x Dudino Meneses 868 (44%)**. Print em `cards/melhores-do-ano/campeao-votos/print-final.jpg`.
- Card do campeão com o print em círculo (`campeao-votos.jpg`) agendado 21h35: IG 373816110, FB 373816111.
