"""Serve this installer only on the local machine."""
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser


if __name__ == '__main__':
    folder = Path(__file__).resolve().parent
    if not (folder / 'image.json').is_file():
        raise SystemExit('Build the installer with build_installer.py first.')
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(folder))
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        url = 'http://127.0.0.1:%s/' % server.server_port
        print('Open in Chrome or Edge:', url, flush=True)
        print('Close this window to stop the server.', flush=True)
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
