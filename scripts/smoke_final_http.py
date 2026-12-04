import functools,http.server,threading,urllib.request,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT)))
thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}'
try:
 for path in ['/','/app.js','/styles.css','/data/books.js','/data/books.json','/admin.html']:
  with urllib.request.urlopen(base+path,timeout=5) as r:assert r.status==200;body=r.read();assert body;print('HTTP 200',path,len(body))
finally:server.shutdown();server.server_close();thread.join()
