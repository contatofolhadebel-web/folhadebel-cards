import sys,html
T="/home/user/folhadebel-cards/tools"
P=["Recebo com tristeza, mas com muita tranquilidade, a decisão da Câmara Municipal de Belford Roxo de rejeitar, na sessão desta quarta-feira, 2 de dezembro, as contas de governo referentes ao exercício de 2024.",
"O que mais me entristece é ver que, na minha avaliação, a politicagem e a perseguição política se sobrepuseram ao trabalho que realizamos e às transformações que Belford Roxo viveu durante a nossa gestão. Tenho orgulho do que construímos com a nossa equipe e sou grato à população pela confiança que depositou em mim.",
"Respeito o papel da Câmara Municipal e reconheço a importância da fiscalização das contas públicas. Na minha avaliação, a decisão de hoje segue a mesma lógica política que marcou a rejeição das contas de 2021 e 2022 e representa uma nova tentativa de me tornar inelegível.",
"A rejeição das contas, por si só, não comprova corrupção ou desvio de recursos públicos, nem gera inelegibilidade automática. Em relação ao exercício de 2024, minha defesa sustenta que os apontamentos do Tribunal de Contas do Estado do Rio de Janeiro (TCE-RJ) não demonstram conduta dolosa de minha parte.",
"Ao analisar as impugnações ao meu registro de candidatura ao Senado em 2026, o Tribunal Regional Eleitoral do Rio de Janeiro (TRE-RJ) entendeu que, em relação às contas de 2021 e 2022, não ficou configurado o dolo exigido para caracterizar a inelegibilidade. Meu registro foi deferido por unanimidade, e pude disputar a eleição.",
"Seguirei à disposição para prestar os esclarecimentos necessários, com serenidade, respeito às instituições e o mesmo compromisso que sempre tive com a população de Belford Roxo."]
H=[(0,"Recebo com tristeza, mas com muita tranquilidade"),
   (1,"a politicagem e a perseguição política se sobrepuseram ao trabalho que realizamos"),
   (3,"A rejeição das contas, por si só, não comprova corrupção ou desvio de recursos públicos, nem gera inelegibilidade automática."),
   (5,"Seguirei à disposição para prestar os esclarecimentos necessários")]
def page(step):
    ps=[]
    for i,p in enumerate(P):
        t=html.escape(p)
        for j,(pi,frase) in enumerate(H):
            if pi==i:
                f=html.escape(frase); cls="on" if j==step else ("done" if j<step else "")
                t=t.replace(f,f'<mark class="{cls}" id="h{j}">{f}</mark>')
        ps.append(f"<p>{t}</p>")
    fonts="".join(f"@font-face{{font-family:Saira;src:url('file://{T}/fonts/Saira-{n}.ttf');font-weight:{w}}}" for n,w in [("Regular",400),("SemiBold",600),("Bold",700),("ExtraBold",800),("Black",900)])
    return f"""<!doctype html><meta charset=utf-8><style>{fonts}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;background:url(fundo.jpg) center/cover;font-family:Saira}}
.tag{{position:absolute;left:70px;top:250px;background:#1967f7;color:#fff;font-weight:800;font-size:44px;padding:10px 26px;letter-spacing:.03em}}
.viewport{{position:absolute;left:70px;right:70px;top:340px;height:1080px;overflow:hidden;border-radius:6px;box-shadow:0 30px 80px rgba(0,0,0,.55)}}
.paper{{position:absolute;left:0;right:0;top:0;background:#fbfaf7;padding:60px 64px 70px;transition:none}}
h1{{font-weight:900;font-size:50px;color:#12225c;letter-spacing:.06em;margin-bottom:34px;border-bottom:4px solid #1967f7;padding-bottom:16px}}
p{{font-family:Georgia,serif;font-size:34px;line-height:1.5;color:#6d6d6d;margin-bottom:26px}}
mark{{background:transparent;color:#6d6d6d}}
mark.on{{background:linear-gradient(transparent 8%,#ffe14d 8%,#ffe14d 92%,transparent 92%);color:#111;font-weight:700}}
mark.done{{background:rgba(255,225,77,.35);color:#333}}
.ass{{font-family:Saira;font-weight:700;font-size:32px;color:#12225c;margin-top:30px}}
.ass small{{display:block;font-weight:400;font-size:28px;color:#555}}
</style><body><div class=tag>EM NOTA, WAGUINHO DIZ:</div>
<div class=viewport><div class=paper id=pp><h1>NOTA OFICIAL</h1>{''.join(ps)}<div class=ass>Wagner dos Santos Carneiro (Waguinho)<small>Ex-prefeito de Belford Roxo</small></div></div></div>
<script>
const m=document.getElementById('h{step}'),pp=document.getElementById('pp'),vh=1080;
let y=0; if(m){{const r=m.getBoundingClientRect(),pr=pp.getBoundingClientRect();y=(r.top-pr.top)+r.height/2-vh*0.42;}}
y=Math.max(0,Math.min(y,pp.offsetHeight-vh)); pp.style.top=(-y)+'px'; document.body.dataset.ok=1;
</script>"""
for s in range(4): open(f"nota{s}.html","w").write(page(s))
