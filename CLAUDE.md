# Folha de Bel: regras do projeto

## Foto de pessoa: o usuário envia ou o Claude busca
Sempre que um post (card estático, card duplo ou referência para arte gerada com Gemini)
precisar de foto de pessoa e o usuário ainda não tiver mandado a imagem, perguntar antes
com o seletor (AskUserQuestion), opções "Eu envio a foto" e "Pode buscar":
**"Você envia a foto ou eu busco?"**

- **Eu envio**: esperar a imagem.
- **Pode buscar**: rodar uma vez para todas as pessoas
  `python3 tools/buscar_fotos.py "Nome 1" "Nome 2" --out fotos/busca`
  Ele pesquisa no Google (via Gemini) notícias recentes, pega a foto principal de cada
  matéria, descarta logos, fotos pequenas, bancos de imagem e matérias com mais de 180 dias,
  e ordena da mais recente para a mais antiga. Mostrar o `painel.jpg` de cada pessoa e
  perguntar **"Qual foto de cada um?"**. Conferir se a foto é mesmo da pessoa (matérias com
  duas pessoas podem trazer a foto da outra). Guardar veículo e link da escolhida para crédito.
- Não usar Wikipedia nem banco de imagem (Getty, Shutterstock) sem o usuário pedir.

A chave do Gemini é segredo de rede do ambiente "Folha" (header `x-goog-api-key`).
Modelo de texto atual: `gemini-3.8-flash` (o `gemini-2.5-flash` não está mais disponível).

## Reels autoral (comando "autoral")
Quando o usuário escrever **"autoral"** (ou "matéria autoral", "reels autoral", "com narração nossa")
junto com vídeos e fotos de um fato, seguir a seção "Reels AUTORAL" de `skills/fluxo-folha-de-bel/SKILL.md`:
roteiro em tabela para aprovar, busca para conferir números e nomes, narração com a voz Fernando
(ElevenLabs `eleven_v3`, carioca), legenda na tela palavra por palavra (Montserrat), trilha do
ElevenLabs Music, print de outra página com crédito e intro no fim. A montagem é feita por
`skills/fluxo-folha-de-bel/scripts/autoral.py roteiro.json` (modelo em `autoral-exemplo.json`).

A pasta `skills/` guarda a versão atual das skills `fluxo-folha-de-bel` e `legenda-instagram-folha-de-bel`
(é a fonte para reenviar no claude.ai quando mudar). A chave do ElevenLabs entra pelo proxy do ambiente.
