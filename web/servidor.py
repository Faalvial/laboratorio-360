"""Servidor local del recorrido. Igual que `py -m http.server`, pero pide al navegador que
revise cada archivo en cada carga, para que nunca mezcle una página nueva con código viejo.

Uso, desde la carpeta web:  py servidor.py   (luego abrir http://localhost:8000)
"""
import functools
import http.server
import pathlib
import sys

PUERTO = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
CARPETA = pathlib.Path(__file__).resolve().parent


class SinCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()


http.server.SimpleHTTPRequestHandler.extensions_map['.js'] = 'text/javascript'
manejador = functools.partial(SinCache, directory=str(CARPETA))
with http.server.ThreadingHTTPServer(('127.0.0.1', PUERTO), manejador) as servidor:
    print(f'Recorrido en http://localhost:{PUERTO}  (Ctrl+C para detener)')
    servidor.serve_forever()
