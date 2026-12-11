# Receives frames POSTed by a page (text/plain JSON), one file each, for the report's video
import http.server, os, sys
OUT = sys.argv[1]
class H(http.server.BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); body = self.rfile.read(n)
        name = self.path.strip("/").replace("/", "_") or "post"
        open(os.path.join(OUT, name), "wb").write(body)
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(b"ok")
    def do_GET(self):
        page = b"""<!doctype html><meta charset=utf-8><title>frame sink</title><body>frame sink<script>
let n = 0;
if (location.hash.length > 1) {
  const [name, data] = location.hash.slice(1).split('=', 2);
  fetch('/' + name, {method: 'POST', body: data}).then(r => { document.body.textContent = 'saved ' + name + ' ' + data.length; });
}
addEventListener('message', async (e) => {
  if (!e.data || !e.data.name) return;
  await fetch('/' + e.data.name, {method: 'POST', body: e.data.body});
  n++; document.body.textContent = 'frames ' + n;
  e.source && e.source.postMessage({ack: e.data.name}, '*');
});
</script>"""
        self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(page)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", 8091), H).serve_forever()
