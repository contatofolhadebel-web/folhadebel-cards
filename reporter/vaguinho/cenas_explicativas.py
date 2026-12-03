"""Cenas explicativas do reels do caso Vaguinho (estilo tools/explicativo.py).
Cada função recebe as palavras do trecho (com tempos) e devolve a cena."""
from montar import marca

VERM, AZUL = "#e2232d", "#1967f7"


def s1(P):  # gancho: celular com as mensagens (fica entre o logo e o título da intro)
    return {"elementos": [
        {"tipo": "celular", "x": 540, "y": 760, "t0": 0, "baloes": [
            {"texto": "Tô até meio bolado de botar os mlk pra cobrar.", "t0": 0.2, "alt": 190},
            {"texto": "Coloca pra cobrar desarmado", "t0": 0.9}]}]}


def s3(P):
    return {"elementos": [
        {"tipo": "icone", "nome": "camara", "x": 320, "y": 640, "esc": 0.62, "t0": 0},
        {"tipo": "fita", "texto": "VEREADOR", "x": 320, "y": 860, "tam": 60, "t0": 0.2},
        {"tipo": "icone", "nome": "grupo", "x": 770, "y": 1040, "esc": 0.8, "t0": marca(P, "milícia") - 0.2},
        {"tipo": "fita", "texto": "MILÍCIA", "x": 770, "y": 1170, "tam": 60, "t0": marca(P, "milícia")},
        {"tipo": "fio", "de": [430, 860], "ate": [700, 980], "t0": marca(P, "braço")},
        {"tipo": "texto", "texto": "BRAÇO POLÍTICO", "x": 540, "y": 1330, "tam": 110, "cor": VERM, "t0": marca(P, "braço")},
        {"tipo": "fita", "texto": "JUNINHO VARÃO: FORAGIDO", "x": 540, "y": 1450, "tam": 50, "t0": marca(P, "Juninho")}]}


def s4(P):
    return {"elementos": [
        {"tipo": "fita", "texto": "COBRANÇA DE TAXA", "x": 540, "y": 330, "tam": 70, "t0": 0},
        {"tipo": "pinos", "itens": [
            {"texto": "GRAMA", "x": 360, "y": 640, "t0": marca(P, "Grama")},
            {"texto": "MIGUEL COUTO", "x": 640, "y": 760, "t0": marca(P, "Miguel")},
            {"texto": "FIGUEIRA", "x": 400, "y": 930, "t0": marca(P, "Figueira")},
            {"texto": "VILA DE CAVA", "x": 760, "y": 560, "t0": marca(P, "Vila"), "cinza": True},
            {"texto": "POSSE", "x": 780, "y": 1000, "t0": marca(P, "Posse"), "cinza": True},
            {"texto": "CERÂMICA", "x": 560, "y": 1110, "t0": marca(P, "Cerâmica"), "cinza": True}]},
        {"tipo": "texto", "texto": "COMÉRCIO · MOTOTÁXI · VANS", "x": 540, "y": 1330, "tam": 62, "t0": 0.6},
        {"tipo": "texto", "texto": "● DOMÍNIO", "x": 400, "y": 1420, "tam": 46, "cor": "#d1202b", "t0": marca(P, "Vila")},
        {"tipo": "texto", "texto": "● EXPANSÃO", "x": 690, "y": 1420, "tam": 46, "cor": "#8d8a80", "t0": marca(P, "Vila")}]}


def s5(P):
    return {"elementos": [
        {"tipo": "celular", "x": 540, "y": 760, "t0": 0, "baloes": [
            {"texto": "Coloca pra cobrar desarmado", "t0": 0.1, "alt": 150},
            {"texto": "Mensagem aberta", "lado": "esq", "unica": True, "hora": "09:46", "t0": marca(P, "vereador"), "alt": 130},
            {"texto": "Mensagem aberta", "lado": "esq", "unica": True, "hora": "09:47", "t0": marca(P, "vereador") + 0.5}]},
        {"tipo": "fita", "texto": "VISUALIZAÇÃO ÚNICA", "x": 540, "y": 1330, "tam": 80, "t0": marca(P, "visualização")}]}


def s6(P):
    q, u, d, c = marca(P, "quatro"), marca(P, "um"), marca(P, "dois"), marca(P, "cento")
    return {"elementos": [
        {"tipo": "texto", "texto": "25 DENUNCIADOS", "x": 540, "y": 330, "tam": 120, "t0": 0, "t1": c},
        {"tipo": "pessoas", "n": 25, "colunas": 5, "x": 540, "y": 560, "esp": 150, "esc": 1.1, "t0": 0.2, "passo": 0.04, "t1": c,
         "destaques": [{"de": 0, "ate": 4, "cor": AZUL, "t0": q}, {"de": 4, "ate": 5, "cor": "#0e8a5f", "t0": u},
                       {"de": 5, "ate": 7, "cor": "#e8742a", "t0": d}]},
        {"tipo": "fita", "texto": "4 PMs", "x": 250, "y": 1330, "tam": 56, "t0": q, "t1": c},
        {"tipo": "fita", "texto": "1 POLICIAL CIVIL", "x": 640, "y": 1330, "tam": 56, "t0": u, "t1": c},
        {"tipo": "fita", "texto": "2 POLICIAIS PENAIS", "x": 540, "y": 1430, "tam": 56, "t0": d, "t1": c},
        {"tipo": "icone", "nome": "dinheiro", "x": 540, "y": 760, "esc": 1.3, "t0": c},
        {"tipo": "texto", "texto": "R$ 190 MIL", "x": 540, "y": 1050, "tam": 170, "cor": VERM, "t0": c + 0.2},
        {"tipo": "fita", "texto": "APREENDIDOS NA OPERAÇÃO", "x": 540, "y": 1210, "tam": 64, "t0": c + 0.4}]}


def s7(P):
    return {"elementos": [
        {"tipo": "placa", "texto": "SET 2026", "x": 330, "y": 420, "tam": 110, "t0": 0},
        {"tipo": "icone", "nome": "urna", "x": 540, "y": 820, "esc": 1.05, "t0": 0.2},
        {"tipo": "fita", "texto": "DEPUTADO ESTADUAL", "x": 540, "y": 1120, "tam": 62, "t0": marca(P, "deputado")},
        {"tipo": "carimbo", "texto": "CANDIDATURA BARRADA", "x": 540, "y": 800, "tam": 84, "t0": marca(P, "barrado")},
        {"tipo": "texto", "texto": "TRE-RJ", "x": 540, "y": 1270, "tam": 120, "cor": VERM, "t0": marca(P, "TRE")},
        {"tipo": "texto", "texto": "INDÍCIOS DE LIGAÇÃO COM O CRIME ORGANIZADO", "x": 540, "y": 1380, "tam": 40, "t0": marca(P, "indícios")}]}


def s8(P):
    return {"elementos": [
        {"tipo": "icone", "nome": "camara", "x": 540, "y": 720, "esc": 0.9, "t0": 0},
        {"tipo": "fita", "texto": "DEFESA: SEM RESPOSTA", "x": 540, "y": 330, "tam": 56, "t0": 0.1},
        {"tipo": "fita", "texto": "CÂMARA: NÃO VAI COMENTAR", "x": 540, "y": 430, "tam": 56, "rot": 2, "t0": marca(P, "Câmara")},
        {"tipo": "texto", "texto": "TEM QUE AFASTAR?", "x": 540, "y": 1080, "tam": 120, "cor": VERM, "t0": marca(P, "aí")},
        {"tipo": "fita", "texto": "COMENTA AQUI", "x": 540, "y": 1220, "tam": 70, "t0": marca(P, "comenta")}]}


CENAS = {"s1": s1, "s3": s3, "s4": s4, "s5": s5, "s6": s6, "s7": s7, "s8": s8}
