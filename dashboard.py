import glob
from http.server import BaseHTTPRequestHandler, HTTPServer
from analyze import analyze, D, MIN_PSR

def card(path):
    try:
        x, tau, psr = analyze(path)
    except Exception as e:
        return f"<h3>{path}</h3><p>Cannot read: {e}</p>"
    ok = psr >= MIN_PSR and 0 <= x <= D
    px = 20 + 360*x/D
    mark = f'<circle cx="{px:.0f}" cy="30" r="10" fill="red"/>' if ok else ""
    return f'''<h3>{path}: {"OK" if ok else "RETRY"}</h3>
<svg width="400" height="70"><rect x="20" y="22" width="360" height="16" fill="#9cf"/>{mark}
<text x="10" y="62">S1</text><text x="370" y="62">S2</text></svg>
<p>{f"Leak {x:.2f} m from S1" if ok else "No reliable position"} | tau {tau*1000:+.2f} ms | PSR {psr:.0f}</p>'''

class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        body = "".join(card(p) for p in sorted(glob.glob("*.wav"))) or "<p>No WAV files.</p>"
        html = f'<meta charset="utf-8"><meta http-equiv="refresh" content="3"><h1>HydroEcho</h1>{body}'
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode())

print("Open http://localhost:8000  (Ctrl+C to stop)")
HTTPServer(("127.0.0.1", 8000), Page).serve_forever()
