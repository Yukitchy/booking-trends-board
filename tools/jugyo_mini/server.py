#!/usr/bin/env python3
"""じゅぎょうログ（mini・実名版）の配信。Tailscale の IP にだけ bind する（先生側は mini 限定）。

  GET  /...                 ~/jugyo-log/site/ を配る
  POST /api/approve         {"name","date","ok":true|false}  ノートを確認OK／下書きに戻す
  POST /api/issue           {"name"}                         生徒用リンクを発行（発行済みならそのまま）
  POST /api/rotate          {"name"}                         リンクを作り直す
  POST /api/rebuild         {}                               カルテ・ノートからサイトを作り直す
  POST /api/notebook        {"name","master"}              復習ノート本体をマスター合言葉で開く（目次）
  POST /api/notebook-lesson {"name","master","id"}         復習ノート本体の1回分
  POST /api/notebook-audio  {"name","master","id","n"}     復習ノート本体の音声（mp3）
  どの POST も ヘッダー X-Jugyo: 1 が必要（他のサイトからの勝手な送信を弾く）。
  返事は {"ok":true,"student":{url,issued,notes},"push":"…"}

  server.py --bind 100.89.16.80 --port 8898
"""
import argparse, json, sys, threading, traceback
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_site as B, notebook as NB, notes as N  # noqa: E402

LOCK = threading.Lock()


class H(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        self.send_header("Referrer-Policy", "no-referrer")
        super().end_headers()

    def reply(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.headers.get("X-Jugyo") != "1":
            return self.reply(403, {"ok": False, "error": "forbidden"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            req = json.loads(self.rfile.read(n) or b"{}")
            if self.path == "/api/notebook-audio":
                body = NB.audio(req.get("name", ""), req.get("master", ""), req.get("id", ""), req.get("n", ""))
                self.send_response(200)
                self.send_header("Content-Type", "audio/mpeg")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            with LOCK:
                out = self.handle_api(self.path, req)
            self.reply(200, dict(ok=True, **out))
        except SystemExit as e:
            self.reply(400, {"ok": False, "error": str(e)})
        except Exception as e:
            traceback.print_exc()
            self.reply(500, {"ok": False, "error": str(e)[:300]})

    def handle_api(self, path, req):
        name = req.get("name", "")
        push = ""
        if path == "/api/approve":
            issued = N.set_status(name, req["date"], "ok" if req.get("ok") else "draft")
            if issued:
                push = N.publish()
        elif path in ("/api/issue", "/api/rotate"):
            _, changed = N.issue(name, rotate=(path == "/api/rotate"))
            if changed:
                push = N.publish()
        elif path == "/api/notebook":
            return {"notebook": NB.index(name, req.get("master", ""))}
        elif path == "/api/notebook-lesson":
            return {"lesson": NB.lesson(name, req.get("master", ""), req.get("id", ""))}
        elif path == "/api/rebuild":
            B.build()
            return {"push": ""}
        else:
            raise SystemExit("unknown api")
        B.build()  # ノートの状態・発行状況をカルテ側（ノートタブ等）にも反映
        return {"student": B.teacher_notes().get(name), "push": push}

    def log_message(self, fmt, *a):
        sys.stderr.write("%s %s\n" % (self.log_date_time_string(), fmt % a))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bind", default="100.89.16.80")
    ap.add_argument("--port", type=int, default=8898)
    a = ap.parse_args()
    B.build()
    srv = ThreadingHTTPServer((a.bind, a.port), partial(H, directory=str(N.SITE)))
    print("serving %s on http://%s:%d/" % (N.SITE, a.bind, a.port), flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
