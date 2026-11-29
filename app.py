"""Servidor local con persistencia SQLite; GitHub Pages utiliza IndexedDB."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse,parse_qs
import json, database
ROOT=Path(__file__).resolve().parent
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kw):super().__init__(*args,directory=str(ROOT),**kw)
    def reply(self,obj,status=200):
        b=json.dumps(obj,ensure_ascii=False,allow_nan=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        u=urlparse(self.path)
        if u.path=='/api/history':
            k=parse_qs(u.query).get('id',[None])[0];d=database.read(k) if k else database.listing();self.reply(d if d is not None else {'error':'No encontrado'},200 if d is not None else 404)
        elif u.path.endswith('.sqlite3') or u.path.endswith('.sqlite3-wal') or u.path.endswith('.sqlite3-shm'):self.send_error(404)
        else:super().do_GET()
    def do_POST(self):
        if self.path!='/api/history':self.send_error(404);return
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=25_000_000:raise ValueError('Tamaño inválido')
            d=json.loads(self.rfile.read(n));self.reply({'id':database.save(d)},201)
        except (ValueError,KeyError,TypeError) as e:self.reply({'error':str(e)},400)
if __name__=='__main__':
    print('SIMTELE-RISK: http://127.0.0.1:8000')
    ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
