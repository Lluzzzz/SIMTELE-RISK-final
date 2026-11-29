from pathlib import Path
from playwright.sync_api import sync_playwright
import json, mimetypes
ROOT=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':1000}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def route(r):
  url=r.request.url; from urllib.parse import urlparse,unquote
  path=unquote(urlparse(url).path).removeprefix('/SIMTELE-RISK-Semana3/');f=ROOT/(path or 'index.html')
  if f.is_file(): r.fulfill(status=200,body=f.read_bytes(),content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream')
  else:r.fulfill(status=404,body='')
 import re
 html=(ROOT/'index.html').read_text()
 html=re.sub(r'<script src="([^"]+)"></script>',lambda m:'<script>'+ (ROOT/m[1]).read_text().replace('</script>','<\\/script>')+'</script>',html)
 page.set_content(html,wait_until='domcontentloaded');page.wait_for_function('typeof Vinculos !== "undefined"'); count=0
 for i in range(4):
  page.evaluate(f'show({i})')
  for j in range(3):
   page.select_option('#scenario',str(j));page.evaluate('preset();execute()');page.wait_for_selector('#integratedPanel');
   n=page.locator('#traceMethod option').count(); assert n>0
   for k in range(n):
    page.select_option('#traceMethod',str(k));page.evaluate("$('traceIndex').value=$('traceIndex').max;showTrace()")
    assert page.locator('#traceBody table tbody tr').count()>0;count+=1
  if i==3:
   page.fill('#sensorThreshold','0.6');page.evaluate('recalibrate()');assert 'actualizados' in page.locator('#extensionMsg').inner_text();page.evaluate('customSensor()');assert page.evaluate('!!data.custom');assert page.evaluate('JSON.stringify(rerunComplete(data))===JSON.stringify(data)');
   page.locator('#integratedPanel').scroll_into_view_if_needed();page.locator('#integratedChart').screenshot(path='/mnt/data/SIMTELE_Integracion_Sensores.png')
 assert not errors,errors
 print(json.dumps({'escenarios':12,'metodos_y_extensiones':count,'relanzamiento_en_memoria':True,'indexeddb_publico':False,'errores_js':len(errors)}))
 b.close()
