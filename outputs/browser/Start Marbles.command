#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python3 - <<'PY'
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import threading, webbrowser
# Let the OS select a free local port; no conflict with other preview servers.
server=ThreadingHTTPServer(('127.0.0.1',0), SimpleHTTPRequestHandler)
url='http://127.0.0.1:%d/' % server.server_port
print('Marbles is available at '+url, flush=True)
print('Opening Marbles in your browser…', flush=True)
threading.Timer(.5, lambda:webbrowser.open(url)).start()
try: server.serve_forever()
except KeyboardInterrupt: pass
finally: server.server_close()
PY
