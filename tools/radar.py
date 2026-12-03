#!/usr/bin/env python3
"""Radar de notícias da Folha de Bel: busca as pautas do dia via Google Search do Gemini.

Roda quatro buscas em paralelo (Belford Roxo, Baixada, Brasil, Rio) e imprime o texto de cada uma
com a lista de fontes. É só a triagem: a nota de cada pauta e a checagem em duas fontes seguem as
regras de RADAR.md.

Uso:
  python3 tools/radar.py                 (hoje)
  python3 tools/radar.py --data 2026-12-03
Precisa da chave do Gemini como segredo de rede do ambiente (host generativelanguage.googleapis.com,
header x-goog-api-key); se GEMINI_API_KEY estiver definida, é usada.
"""
import argparse, concurrent.futures as cf, datetime, json, os, urllib.request

MODELO = os.environ.get("GEMINI_TEXT_MODEL", "gemini-3.8-flash")
API = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro",
         "outubro", "novembro", "dezembro"]
DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]


def consultas(d):
    hoje = f"{DIAS[d.weekday()]}, {d.day} de {MESES[d.month - 1]} de {d.year}"
    ontem = d - datetime.timedelta(days=1)
    janela = f"entre {ontem.day} de {MESES[ontem.month - 1]} e {d.day} de {MESES[d.month - 1]} de {d.year}"
    return [
        ("BELFORD ROXO", f"Notícias de Belford Roxo (RJ) publicadas {janela}: prefeitura, servidores, Câmara "
         "Municipal, segurança, polícia, obras, saúde, educação, serviços, eventos, esporte. Liste até 8, cada uma "
         "com a data do FATO (não só da matéria), fato concreto (números, nomes, bairros) e veículo."),
        ("BAIXADA", f"Notícias da Baixada Fluminense (Nova Iguaçu, Duque de Caxias, São João de Meriti, Nilópolis, "
         f"Mesquita, Queimados, Japeri, Magé, Seropédica, Itaguaí) publicadas {janela}: segurança, serviços públicos, "
         "prefeituras, transporte, chuvas, saúde. Liste 8 com data do fato, município, fato concreto e veículo."),
        ("BRASIL", f"Notícias mais importantes do Brasil hoje, {hoje}: política nacional, Planalto, Congresso, STF, "
         "economia e serviços que afetam o bolso (13º, salário mínimo, INSS, Bolsa Família, conta de luz, "
         "combustíveis). Liste 8 com data, fato concreto e veículo."),
        ("RIO", f"Notícias relevantes de hoje, {hoje}, no estado do Rio de Janeiro: governo do estado, Alerj, "
         "segurança pública, transporte (trens, ônibus, BRT), clima e chuvas (diga quais regiões e municípios), "
         "saúde, concursos e utilidade pública. Liste 8 com data, fato concreto e veículo."),
    ]


def buscar(q):
    corpo = {"contents": [{"parts": [{"text": q}]}], "tools": [{"google_search": {}}]}
    cab = {"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "proxy")}
    req = urllib.request.Request(API, data=json.dumps(corpo).encode(), headers=cab)
    c = json.load(urllib.request.urlopen(req, timeout=300))["candidates"][0]
    texto = "".join(p.get("text", "") for p in c["content"]["parts"])
    fontes = sorted({ch["web"].get("title") for ch in c.get("groundingMetadata", {}).get("groundingChunks", [])
                     if "web" in ch})
    return texto, fontes


def main():
    ap = argparse.ArgumentParser(description="Radar de notícias da Folha de Bel")
    ap.add_argument("--data", help="AAAA-MM-DD (padrão: hoje)")
    a = ap.parse_args()
    d = datetime.date.fromisoformat(a.data) if a.data else datetime.date.today()
    qs = consultas(d)
    with cf.ThreadPoolExecutor(len(qs)) as ex:
        for (bloco, _), (texto, fontes) in zip(qs, ex.map(lambda x: buscar(x[1]), qs)):
            print("=" * 80); print(f"## {bloco}\n"); print(texto); print("\nFONTES:", ", ".join(fontes))


if __name__ == "__main__":
    main()
