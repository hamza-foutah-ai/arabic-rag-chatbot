"""Tiny web chat with no extra dependencies.

    python web.py            # then open http://localhost:8000
"""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

from ragbot import RagBot, get_llm

BOT = RagBot(os.getenv("DOCS", "data/sample_docs"), get_llm())

PAGE = """<!doctype html><html lang="ar" dir="auto"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Company Assistant</title>
<style>
body{font-family:system-ui,sans-serif;max-width:640px;margin:24px auto;padding:0 16px;background:#f6f7f9}
#log div{padding:10px 14px;border-radius:12px;margin:8px 0;white-space:pre-wrap}
.me{background:#0b3b2e;color:#fff;margin-left:20%}.bot{background:#fff;margin-right:20%}
small{color:#777}form{display:flex;gap:8px}input{flex:1;padding:12px;border-radius:10px;border:1px solid #ccc}
button{padding:12px 18px;border:0;border-radius:10px;background:#b8892b;color:#fff}
</style>
<h2>Company Assistant / مساعد الشركة</h2>
<div id="log"></div>
<form id="f"><input id="q" dir="auto" placeholder="اسأل سؤالك... / Ask a question" autofocus><button>Send</button></form>
<script>
const log=document.getElementById('log');
function add(cls,text,src){const d=document.createElement('div');d.className=cls;d.dir='auto';d.textContent=text;
 if(src){const s=document.createElement('small');s.textContent='\\n'+src;d.appendChild(s);}log.appendChild(d);}
document.getElementById('f').onsubmit=async e=>{e.preventDefault();const q=document.getElementById('q');
 if(!q.value.trim())return;add('me',q.value);const r=await fetch('/ask',{method:'POST',body:JSON.stringify({question:q.value})});
 const a=await r.json();add('bot',a.text,a.sources.length?'sources: '+a.sources.join(', '):'');q.value='';};
</script></html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._send(200, PAGE.encode(), "text/html; charset=utf-8")

    def do_POST(self):
        if self.path != "/ask":
            return self._send(404, b"not found", "text/plain")
        length = int(self.headers.get("Content-Length", 0))
        question = json.loads(self.rfile.read(length) or b"{}").get("question", "")
        answer = BOT.ask(question)
        body = json.dumps({"text": answer.text, "sources": answer.sources}, ensure_ascii=False)
        self._send(200, body.encode(), "application/json; charset=utf-8")


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    print(f"Open http://localhost:{port}")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
