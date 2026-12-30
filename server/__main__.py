import argparse
import json
import secrets
import sqlite3
import subprocess
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .board import Board

WEB = Path(__file__).resolve().parents[1] / 'web'
FILES = {'/': ('index.html', 'text/html'), '/app.js': ('app.js', 'text/javascript'),
         '/style.css': ('style.css', 'text/css')}


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, mime='application/json', code=200):
        if isinstance(body, dict):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy',
                         "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get('Host') != self.server.host:
            return self.send_error(403)
        if self.path == '/board':
            return self.reply(dict(**self.server.board.snapshot(), token=self.server.token))
        if self.path not in FILES:
            return self.send_error(404)
        name, mime = FILES[self.path]
        self.reply((WEB / name).read_bytes(), mime)

    def do_POST(self):
        if (self.path != '/board' or self.headers.get('Host') != self.server.host
                or self.headers.get('Origin') != 'http://' + self.server.host
                or self.headers.get('X-Workspace') != self.server.token):
            return self.send_error(403)
        try:
            size = int(self.headers.get('Content-Length', 0))
            if not 0 < size <= 1000000:
                return self.send_error(413)
            data = self.rfile.read(size)
            key = self.server.board.change(json.loads(data))
        except (ValueError, KeyError, TypeError, AttributeError, sqlite3.ProgrammingError) as err:
            return self.reply({'error': str(err)}, code=400)
        except (OSError, subprocess.SubprocessError):
            return self.reply({'error': 'Codex could not finish. Check CLI login and permissions.'}, code=502)
        self.reply({'id': key})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--data', type=Path, default=Path.home() / '.hoard-co-work')
    parser.add_argument('--codex', action='store_true', help='Offer real Codex calls from the composer')
    parser.add_argument('--open', action='store_true', help='Open your default browser')
    args = parser.parse_args()
    args.data.mkdir(parents=True, exist_ok=True, mode=0o700)
    with ThreadingHTTPServer(('127.0.0.1', args.port), Handler) as http:
        http.host = '127.0.0.1:' + str(http.server_port)
        http.token = secrets.token_urlsafe(32)
        http.board = Board(args.data / 'board.sqlite3', args.codex)
        url = 'http://' + http.host
        print(url, flush=True)
        if args.open:
            webbrowser.open(url)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
