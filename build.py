"""Build a dependency-free static site and self-contained offline HTMLs."""
import json,pathlib,re,zipfile,shutil
P=pathlib.Path(__file__).parent
OUT=P/'dist'
OUT.mkdir(exist_ok=True)

def js_json(value):return json.dumps(value,ensure_ascii=False).replace('<','\\u003c')
def tr(pt,en,es):return dict(pt=pt,en=en,es=es)
COPY={}
for line in (P/'ui-translations.txt').read_text().splitlines():
 if line.strip():
  pt,en,es=line.split('|');COPY[pt]=dict(en=en,es=es)
def mark(text,tag='span',attributes=''):return f'<{tag} data-i18n="{text}" {attributes}>{text}</{tag}>'
styles=(P/'style.css').read_text()
i18n='const COPY='+js_json(COPY)+';\n'+(P/'i18n.js').read_text()
engine=(P/'app.js').read_text()
config={
 'CCDV-F':dict(title='Developer · Foundations',count=70,
 description=tr('Construa e integre aplicações, agentes e workflows com Claude.','Build and integrate applications, agents and workflows with Claude.','Construye e integra aplicaciones, agentes y flujos de trabajo con Claude.'),
 names=[tr('Agentes e workflows','Agents and workflows','Agentes y flujos de trabajo'),tr('Aplicações e integração','Applications and integration','Aplicaciones e integración'),tr('Claude Code','Claude Code','Claude Code'),tr('Avaliação, testes e depuração','Evaluation, testing and debugging','Evaluación, pruebas y depuración'),tr('Seleção de modelos e otimização','Model selection and optimization','Selección de modelos y optimización'),tr('Prompts e engenharia de contexto','Prompt and context engineering','Prompts e ingeniería de contexto'),tr('Segurança e proteção','Security and safety','Seguridad y protección'),tr('Ferramentas e MCP','Tools and MCP','Herramientas y MCP')],weights=[17,20,8,10,12,15,8,10],
 guide='https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946771/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf',
 note=tr('Guia v1.1, vigente desde 07/12/2026: 70 itens em 120 minutos. O exame inclui 10 itens sem pontuação; aqui todos contam no treino. A distribuição por domínio é aproximada. Filtros por assunto não seguem esses pesos.','Guide v1.1, effective December 7, 2026: 70 items in 120 minutes. The exam includes 10 unscored items; all items count here. Domain distribution is approximate. Topic filters do not follow these weights.','Guía v1.1, vigente desde el 07/12/2026: 70 preguntas en 120 minutos. El examen incluye 10 sin puntuación; aquí todas cuentan. La distribución por dominio es aproximada. Los filtros por tema no siguen estos pesos.')),
 'CCAR-F':dict(title='Architect · Foundations',count=60,
 description=tr('Pratique decisões de arquitetura, orquestração e confiabilidade com Claude.','Practice architecture, orchestration and reliability decisions with Claude.','Practica decisiones de arquitectura, orquestación y fiabilidad con Claude.'),
 names=[tr('Agentes e orquestração','Agent architecture and orchestration','Agentes y orquestación'),tr('Ferramentas e MCP','Tools and MCP','Herramientas y MCP'),tr('Claude Code e workflows','Claude Code and workflows','Claude Code y flujos de trabajo'),tr('Prompts e saídas estruturadas','Prompts and structured outputs','Prompts y salidas estructuradas'),tr('Contexto e confiabilidade','Context and reliability','Contexto y fiabilidad')],weights=[27,18,20,20,15],
 guide='https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794946250/Claude_Certified_Architect_-_Foundations_Exam_Guide.pdf',
 note=tr('Guia v1.1, novembro/2026: 60 itens em 120 minutos. A prova escolhe quatro de seis cenários; este laboratório aplica pesos por domínio, sem reproduzir essa seleção. Filtros por assunto não seguem os pesos gerais.','Guide v1.1, November 2026: 60 items in 120 minutes. The exam chooses four of six scenarios; this lab applies domain weights without reproducing that selection. Topic filters do not follow general weights.','Guía v1.1, noviembre de 2026: 60 preguntas en 120 minutos. El examen elige cuatro de seis escenarios; aquí se aplican pesos por dominio sin reproducir esa selección. Los filtros por tema no siguen los pesos generales.'))
}
selector='<div class="language-picker"><label for="siteLanguage" data-i18n="Idioma">Idioma</label><select id="siteLanguage"><option value="es">ES — Español</option><option value="pt" selected>PT — Português</option><option value="en">EN — English</option></select></div>'
def shell(title,body,header,script,bank=None):
 bank_html='<script id="bank" type="application/json">'+js_json(bank)+'</script>' if bank is not None else ''
 return '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Claude Study Lab · CCDV-F &amp; CCAR-F · PT, EN, ES"><title>'+title+'</title><style>'+styles+'</style></head><body><header><div><strong>✳ Claude Study Lab</strong>'+header+'</div><div class="header-actions">'+selector+('<button id="theme">◐ '+mark('Tema')+'</button>' if bank is not None else '')+'</div></header><div id="saveStatus" role="status"></div>'+body+'<footer>'+mark('Projeto pessoal de estudos.')+'</footer>'+bank_html+'<script>'+script+'</script></body></html>'

def bank_schema(cert,domains):
 bi={'type':'object','required':['en','pt'],'properties':{k:{'type':'string','minLength':1} for k in ['pt','en','es']}}
 question={'type':'object','required':['id','certification','domain','question','options','correct','explanation'],'properties':{'id':{'type':'string','minLength':1},'certification':{'const':cert},'domain':{'type':'integer','minimum':1,'maximum':len(domains)},'question':bi,'explanation':bi,'options':{'type':'array','minItems':4,'maxItems':4,'items':dict(bi,required=['id','en','pt'],properties=dict(bi['properties'],id={'type':'string','minLength':1}))},'correct':{'type':'array','minItems':1,'maxItems':3,'uniqueItems':True,'items':{'type':'string'}},'source':{'type':'string'},'source_url':{'type':'string','format':'uri'}}}
 return {'$schema':'https://json-schema.org/draft/2020-12/schema','title':cert+' · question bank','description':'Unique question IDs; unique option IDs within each question; correct references existing option IDs. Spanish is optional for older imports; the supplied bank and template include all three languages.','type':'object','required':['format','version','certification','questions'],'properties':{'format':{'const':'claude-study-lab-bank'},'version':{'const':2},'certification':{'const':cert},'domains':{'type':'array'},'questions':{'type':'array','minItems':1,'maxItems':2000,'items':question}}}

for cert,cfg in config.items():
 slug=cert.lower();bank=json.loads((P/'questions'/f'{slug}.json').read_text())
 assert len(bank)==150 and len({q['id'] for q in bank})==150
 for q in bank:
  assert q['certification']==cert
  for value in [q['question'],q['explanation'],*q['options']]:assert all(isinstance(value.get(lang),str) and value[lang].strip() for lang in ['pt','en','es'])
 domains=[dict(name=name,weight=weight) for name,weight in zip(cfg['names'],cfg['weights'])]
 schema=bank_schema(cert,domains)
 declarations='\n'.join('const '+key+'='+js_json(value)+';' for key,value in dict(CERT=cert,TRACK_TITLE=cfg['title'],TRACK_DESCRIPTION=cfg['description'],EXAM_COUNT=cfg['count'],DOM=domains,BLUEPRINT_NOTE=cfg['note'],GUIDE=cfg['guide'],BANK_SCHEMA=schema).items())
 declarations+="\nconst BASE=JSON.parse(document.getElementById('bank').textContent);\n"
 other='ccar-f' if cert=='CCDV-F' else 'ccdv-f'
 header=f'<small>{cert} · {cfg["title"]}</small><nav>{mark("Todas as trilhas","a",chr(32)+"href=\"../index.html\"")} {mark("Trocar certificação","a",chr(32)+"href=\"../"+other+"/index.html\"")}</nav>'
 # Theme is kept outside the main app so switching language never clears a session.
 body='<main id="app"></main>'
 page=shell(cert+' · Claude Study Lab',body,header,i18n+'\n'+declarations+engine,bank)
 out=OUT/slug;out.mkdir(exist_ok=True);(out/'index.html').write_text(page)
 (OUT/f'{slug}-study-lab.html').write_text(page)
 data=OUT/'data';data.mkdir(exist_ok=True)
 env=dict(format='claude-study-lab-bank',version=2,certification=cert,domains=[dict(id=i+1,**d) for i,d in enumerate(domains)],questions=bank)
 examples=[json.loads(json.dumps(bank[0])),json.loads(json.dumps(next(q for q in bank if len(q['correct'])>1)))]
 for i,q in enumerate(examples,1):q['id']=cert.replace('-','').lower()+f'-custom-{i:03d}'
 for suffix,value in [('questions',env),('modelo',dict(env,questions=examples)),('schema',schema)]:
  (data/f'{slug}-{suffix}.json').write_text(json.dumps(value,ensure_ascii=False,indent=2))

cards=[]
for cert,cfg in config.items():
 slug=cert.lower();dev=cert=='CCDV-F'
 title='Construa com Claude.' if dev else 'Projete soluções.'
 description='API, agentes, integrações, avaliação, otimização, segurança e MCP.' if dev else 'Arquitetura de agentes, ferramentas, workflows, saídas estruturadas e confiabilidade.'
 card=f'<article class="portal-card {"featured" if dev else ""}"><span class="kicker">{cert} · {cfg["title"]}</span>{mark(title,"h2")}{mark(description,"p","class=\"muted\"")}<span class="badge">150 '+mark('perguntas')+' · '+mark('8 domínios' if dev else '5 domínios')+f'</span><p class="small">{cfg["count"]} '+mark('perguntas')+' · 120 min</p>'+mark('Estudar Developer' if dev else 'Estudar Architect','a',f'class="btn primary" href="{slug}/index.html"')+f'<div class="portal-links">'+mark('HTML offline','a',f'href="{slug}-study-lab.html" download')+mark('Perguntas JSON','a',f'href="data/{slug}-questions.json" download')+mark('Modelo JSON','a',f'href="data/{slug}-modelo.json" download')+'</div></article>'
 cards.append(card)
body='<main><div class="eyebrow">'+mark('Pratique, entenda, evolua')+'</div>'+mark('Duas trilhas. Seu próximo passo.','h1')+mark('Escolha sua certificação. Perguntas, simulados e histórico separados para você estudar com foco.','p','class="muted"')+'<div class="stats"><div class="stat"><b>300</b>'+mark('Perguntas em três idiomas','small')+'</div><div class="stat"><b>PT · EN · ES</b>'+mark('Português, inglês e espanhol','small')+'</div><div class="stat"><b>⏱</b>'+mark('Cronômetros por pergunta','small')+'</div></div><div class="portal-grid" style="margin:28px 0">'+''.join(cards)+'</div><section class="panel">'+mark('Baixar, criar e compartilhar','h2')+mark('Baixe o pacote completo para navegar entre as duas trilhas sem conexão. O HTML individual contém só a trilha escolhida.','p')+mark('Baixar tudo para estudar offline','a','class="btn primary" href="study-lab-offline.zip" download')+mark('Baixe o modelo, edite suas perguntas e importe na certificação certa. Depois compartilhe o HTML atualizado ou o JSON com seus colegas.','p','class="muted"')+mark('O progresso fica neste navegador e é separado por certificação.','p','class="small muted"')+'</section></main>'
(OUT/'index.html').write_text(shell('Claude Study Lab',body,mark('Seu espaço de estudo','small'),i18n))
(OUT/'style.css').write_text(styles)
# Do not leave obsolete generated banks or instructions in the public directory.
for name in ['ccdvf.json','ccarf.json']:(OUT/'data'/name).unlink(missing_ok=True)
(OUT/'LEIA-ME.txt').write_text((P/'README.md').read_text())
with zipfile.ZipFile(OUT/'study-lab-offline.zip','w',zipfile.ZIP_DEFLATED) as archive:
 for file in sorted(OUT.rglob('*')):
  if file.is_file() and file.suffix!='.zip':archive.write(file,file.relative_to(OUT))
print('Built: 300 PT/EN/ES questions, two tracks, question/total timers and offline exports.')
