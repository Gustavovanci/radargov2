from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os,base64
ROOT=Path(__file__).resolve().parents[1]
row={'id':'TEST-ONLY','object':'Registro de teste','org':'Órgão de teste','uf':'SP','city':'São Paulo','mode':'Pregão eletrônico','value':1200,'deadline':'2027-01-01','published':'2026-12-07','supplier':'','url':'https://pncp.gov.br/app/editais'}
sample={'items':[row],'total':1,'pages':1,'loadedAt':'2026-12-07T13:00:00Z','sourceUrl':'https://pncp.gov.br/api/consulta/v1/contratacoes/proposta'}
# Test real ES modules without merging or stripping imports. Only API responses are simulated.
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--allow-file-access-from-files'])
 page=b.new_page(viewport={'width':1440,'height':1050});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def data_uri(s): return 'data:text/javascript;base64,'+base64.b64encode(s.encode()).decode()
 m=data_uri((ROOT/'public/map.js').read_text())
 g=data_uri((ROOT/'public/geovis.js').read_text().replace('./map.js',m))
 c=data_uri((ROOT/'public/classification.js').read_text())
 a=(ROOT/'public/app.js').read_text().replace('./map.js',m).replace('./geovis.js',g).replace('./classification.js',c)
 h=(ROOT/'public/index.html').read_text().replace('<link rel="stylesheet" href="./style.css">','<style>'+(ROOT/'public/style.css').read_text()+'</style>')
 stub="<script>window.fetch=async url=>{const ok=String(url).includes('/api/opportunities');return new Response(JSON.stringify(ok?SAMPLE:{error:'Fonte indisponível para teste'}),{status:ok?200:502})};</script>".replace('SAMPLE',json.dumps(sample,ensure_ascii=False))
 h=h.replace('<script type="module" src="./app.js"></script>',stub+'<script type="module">'+a+'</script>')
 page.set_content(h);page.wait_for_selector('[data-open]',timeout=7000)
 assert page.locator('#nav button').count()==6;assert page.locator('#uf option').count()==28;assert page.locator('.metric-value').first.inner_text()=='1';assert page.locator('.geo-stage svg').count()==1;assert not errors,errors
 page.locator('[data-open]').click();assert 'Registro de teste' in page.locator('#drawerTitle').inner_text();page.locator('[data-close]').click()
 print('PASS: ES modules reais; 6 menus, 28 opções de UF, mapa e registro de teste; zero erros JS.')
 b.close()
