from pathlib import Path
import tempfile, os, json, subprocess, time, urllib.request
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
 data=Path(tmp)
 rows=[dict(id=f'12345678000199-2-{i}/2026',object='Sistema de prontuário eletrônico',org='Órgão sintético de teste',uf='SP',city='São Paulo',supplier='Fornecedor de teste',supplierId='11222333000199',value=100,deadline='2099-01-01',url='https://pncp.gov.br/app/contratos') for i in range(1,62)]
 for k in ('contracts','opportunities'):
  (data/f'{k}.json').write_text(json.dumps({'items':rows if k=='contracts' else [],'coverage':[],'loadedAt':'2026-12-07T13:00:00Z'}))
 env={**os.environ,'RADARGOV_DATA_DIR':tmp,'PORT':'3187'}
 proc=subprocess.Popen(['node','dev.mjs'],cwd=root,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  for _ in range(30):
   try:
    with urllib.request.urlopen('http://127.0.0.1:3187/api/indexed?kind=contracts',timeout=1) as r: payload=json.load(r)
    break
   except Exception: time.sleep(.15)
  assert payload['total']==61 and payload['byUf']['SP']['count']==61 and len(payload['items'])==50
  with sync_playwright() as p:
   b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
   page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   import base64
   def uri(s): return 'data:text/javascript;base64,'+base64.b64encode(s.encode()).decode()
   m=uri((root/'public/map.js').read_text())
   g=uri((root/'public/geovis.js').read_text().replace('./map.js',m))
   js=(root/'public/intelligence.js').read_text().replace('./map.js',m).replace('./geovis.js',g)
   def bridge(source,url):
    if '/api/geography' in url:return {'status':502,'body':'{}'}
    with urllib.request.urlopen('http://127.0.0.1:3187'+url,timeout=5) as r:
     return {'status':r.status,'body':r.read().decode()}
   page.expose_binding('indexFetch',bridge)
   h=(root/'public/intelligence.html').read_text().replace('<link rel="stylesheet" href="./intelligence.css">','<style>'+(root/'public/intelligence.css').read_text()+'</style>')
   stub='<script>window.fetch=async url=>{let r=await window.indexFetch(String(url));return new Response(r.body,{status:r.status})}</script>'
   h=h.replace('<script type="module" src="./intelligence.js"></script>',stub+'<script type="module">'+js+'</script>')
   page.set_content(h);page.wait_for_selector('.metric')
   page.locator('[name=kind]').select_option('contracts');page.wait_for_function("document.querySelector('#pageText').textContent.includes('61')")
   assert page.locator('#rows tr').count()==50 and '61' in page.locator('.metric strong').first.inner_text()
   assert '11222333000199' in page.locator('#ranking').inner_text()
   page.locator('#next').click();page.wait_for_function("document.querySelector('#pageText').textContent.includes('2/2')")
   assert page.locator('#rows tr').count()==11
   page.locator('[name=q]').fill('inexistente');page.locator('form button').click();page.wait_for_function("document.querySelector('#pageText').textContent.includes('0 resultados')")
   assert not errors,errors
   b.close()
  print('PASS: servidor localhost real com acervo sintético isolado; Chromium via ponte de rede; busca, agregação integral, ranking CNPJ e paginação testados em Chromium.')
 finally:
  proc.terminate();proc.wait(timeout=5)
