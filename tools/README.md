# Folha de Bel: gerador de cards

Gera o card 1080x1350 (feed 4:5) usado nas publicações.

## Uso
```
pip install pillow numpy playwright && playwright install chromium
python3 tools/card_noticia.py --foto foto1.jpg foto2.jpg --tag "POLÍCIA | CIDADE" --titulo "TÍTULO DO CARD" --out cards/saida.jpg
```
- 1 foto: enquadramento automático. 2 fotos: card duplo, lado a lado.
- `--pb` tons de cinza (luto, tragédia, polícia). `--urgente` selo URGENTE no lugar da tag.

Fontes: Saira (SIL OFL 1.1, ver `tools/OFL.txt`).

## Busca de fotos recentes (Google via Gemini)
```
python3 tools/buscar_fotos.py "Eduardo Paes" "Douglas Ruas" --out fotos/busca
```
Para cada pessoa: `01.jpg`, `02.jpg`..., `painel.jpg` numerado (veículo e data) e `fontes.json`
(link da matéria, para crédito). `--n` fotos por pessoa (padrão 8), `--dias` idade máxima
da matéria (padrão 180). Precisa da chave do Gemini como segredo de rede do ambiente.
