# Radar de notícias da Folha de Bel

Instruções para rodar o radar de pautas da Folha de Bel (Folha de Belford Roxo) em qualquer chat.
Cole este arquivo no chat e peça: **"roda o radar"**.

## O que é

Uma varredura das notícias das últimas 24 a 48 horas, separada em três blocos e com uma nota de
0 a 10 para cada pauta, para escolher o que vira post de feed, reels ou tela do giro de notícias
no Story.

## 1. Onde buscar (nesta ordem)

1. **Belford Roxo:** prefeitura, Câmara Municipal, servidores, segurança e polícia, obras,
   saúde, educação, serviços, eventos e esporte.
2. **Baixada Fluminense:** Nova Iguaçu, Duque de Caxias, São João de Meriti, Nilópolis, Mesquita,
   Queimados, Japeri, Magé, Seropédica e Itaguaí.
3. **Rio e Brasil:** governo do estado, Alerj, política nacional (Planalto, Congresso, STF),
   economia e serviços que mexem no bolso (13º, salário mínimo, INSS, Bolsa Família, conta de
   luz, combustíveis), clima e chuvas, transporte (trens, ônibus, BRT), concursos e utilidade
   pública.

Busque com a data de hoje escrita por extenso (ex.: "notícias de Belford Roxo de 3 de dezembro de
2026"). Para cada pauta, guarde: **data, fato concreto (números, nomes, bairros) e veículo**.

## 2. Nota (0 a 10)

| Peso | Critério |
|---|---|
| Alto | Acontece em Belford Roxo ou afeta diretamente o morador (dinheiro, serviço, segurança) |
| Alto | É de hoje ou de ontem |
| Médio | Rende imagem forte, número claro no título ou drama humano |
| Médio | Gera comentário (indignação, curiosidade, religião, política local) |
| Baixo | Notícia nacional sem efeito no dia a dia de quem mora na Baixada |

Referência: 9 a 10 é pauta para abrir o dia; 7 a 8 entra no giro; abaixo de 6 só se faltar pauta.

## 3. Formato da resposta

Três tabelas (📍 Belford Roxo, 🗺️ Baixada, 🇧🇷 Rio e Brasil), numeradas em sequência, com as
colunas **#, Notícia (fato em negrito + veículo), Score**. Depois:

- uma sugestão curta do que entra no giro do dia;
- um bloco **⚠️ Para conferir** com o que ainda não foi confirmado;
- a pergunta: **"Quais entram?"**

Não repita pautas que já foram publicadas nos últimos dias.

## 4. Checagem antes de produzir (obrigatória)

O radar é uma triagem: só vira post depois de conferido. Para cada pauta escolhida:

1. **Confirme em pelo menos duas fontes**, de preferência a fonte oficial (site da prefeitura,
   MPRJ, Diário Oficial, Agência Brasil) e um veículo grande (g1, O Dia, Extra, Folha, CNN).
2. **Confira a data do fato, não a da matéria.** Já aconteceu de uma prisão de uma semana antes
   aparecer como "notícia de hoje".
3. **Confira o foco geográfico.** Já aconteceu de um gabinete de crise por chuvas no Centro-Sul e
   na Serra aparecer no radar como "Baixada".
4. **Confira nomes e cargos** (grafia de pessoas, bairros, órgãos). Quando as fontes divergirem,
   avise e use a forma mais frequente ou a oficial.
5. **Valores:** quando houver valor exato e arredondado (ex.: R$ 47,99 milhões e "R$ 50 milhões"),
   prefira o exato no texto e o arredondado no título.
6. Pauta que vem de uma fonte só (portal pequeno, rede social) entra com o aviso
   "precisa confirmar" e não é publicada sem essa confirmação.

## 5. Regras editoriais da Folha

- Atribua tudo o que for relato: "segundo", "afirmou", "informou".
- Quando houver acusação a pessoa ou órgão, inclua o outro lado ou
  "A Folha de Bel segue com o espaço aberto para manifestação de ...".
- Fonte anônima só entra se a redação sabe quem é e checou cargo e vínculo; no texto, use um verbo
  que mostre opinião ("avaliou"), não certeza.
- Não invente fato, número, fonte ou declaração. Na dúvida, pergunte.
- Foto de pessoa: pergunte antes "Você envia a foto ou eu busco?". Não use Wikipedia nem banco de
  imagem (Getty, Shutterstock) sem pedido.

## 6. Depois do radar

Com as pautas escolhidas, os formatos da casa são:

- **Giro de notícias (Story):** abertura animada + uma tela por notícia (tag, título, resumo de
  1 a 2 linhas).
- **Card de feed** (1080x1350): foto, tag, título em caixa alta com faixa azul por linha.
- **Reels:** vídeo em pé com faixa FOLHADEBEL no meio e assinatura; título só na capa.
- **Legenda:** abre com o fato principal (quem, o quê, quando, onde) nos primeiros 125 caracteres,
  frases curtas, até 2.200 caracteres, 3 a 5 hashtags, e fecha com
  "Siga a Folha de Bel no Instagram e acompanhe as principais notícias de Belford Roxo e da
  Baixada Fluminense."

## No repositório folhadebel-cards

- `python3 tools/radar.py` roda as quatro buscas (Belford Roxo, Baixada, Brasil, Rio) via Google
  Search do Gemini e imprime o resultado bruto com as fontes. Use `--data AAAA-MM-DD` para outro
  dia. A nota e a checagem continuam sendo feitas por quem lê.
- `tools/giro.py`, `tools/giro_intro.py`, `tools/insta_tv.py` e o fluxo Folha produzem as peças.
