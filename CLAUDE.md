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

## Narração com o Gemini (TTS)
- Modelo: `gemini-3.8-flash-tts`, voz Charon. Instruções de tom vão no formato
  `# AUDIO PROFILE / ## DIRECTOR'S NOTES / #### TRANSCRIPT`; texto solto antes da fala é lido em voz alta.
- **Pronúncia de Belford Roxo: "BELFORROXO"**, numa palavra só, sem o D. No texto do TTS escrever
  `Belforrôxo` e, nas notas, "se pronuncia 'bél-fôr-RÔ-xo', sem pronunciar o D". Na legenda continua "Belford Roxo".
- O modelo às vezes repete a frase inteira duas vezes: conferir a duração e a transcrição de cada bloco e gerar de novo se vier dobrado.
