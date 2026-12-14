from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit, unquote
import ipaddress
import socket
import sys

ROOT = Path(__file__).resolve().parent / 'site'
PORT = 8765
# Only serve files belonging to this download website, not the parent folder.
ALLOWED = {'/' : ROOT / 'index.html', '/index.html': ROOT / 'index.html'}
for folder in ('assets', 'files'):
    for f in (ROOT / folder).iterdir():
        if f.is_file():
            ALLOWED['/' + folder + '/' + f.name] = f

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def send_head(self):
        request = unquote(urlsplit(self.path).path)
        if request not in ALLOWED:
            self.send_error(404, 'File not found')
            return None
        return super().send_head()
    def end_headers(self):
        self.send_header('X-Content-Type-Options', 'nosniff')
        if unquote(urlsplit(self.path).path).startswith('/files/'):
            filename = ALLOWED[unquote(urlsplit(self.path).path)].name if unquote(urlsplit(self.path).path) in ALLOWED else None
            if filename:
                self.send_header('Content-Disposition', 'attachment; filename="' + filename + '"')
        super().end_headers()
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, '.mtz':'application/octet-stream'}

def default_address():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(('192.0.2.1', 80))
            addr = s.getsockname()[0]
            if ipaddress.ip_address(addr).is_private:
                return addr
    except OSError:
        pass
    return '127.0.0.1'

if __name__ == '__main__':
    suggested = default_address()
    addr = sys.argv[1] if len(sys.argv) > 1 else input('PC Wi-Fi IPv4 address [' + suggested + ']: ').strip() or suggested
    try:
        ip = ipaddress.IPv4Address(addr)
        if not (ip.is_private and not ip.is_unspecified and not ip.is_multicast):
            raise ValueError('Use a private local IPv4 address, not a public address or 0.0.0.0.')
        with ThreadingHTTPServer((addr, PORT), Handler) as server:
            print('\nNoir Outline Download Center is running.', flush=True)
            print('On your phone, open: http://' + addr + ':' + str(PORT), flush=True)
            print('Use the same trusted Wi-Fi network. Keep this window open.', flush=True)
            print('Press Ctrl+C to stop. Do not forward this port to the internet.\n', flush=True)
            server.serve_forever()
    except (ValueError, OSError) as e:
        print('Could not start the server:', e)
        sys.exit(1)
    except KeyboardInterrupt:
        print('\nServer stopped.')
