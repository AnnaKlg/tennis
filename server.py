import http.server
import socketserver
import urllib.request
import json

api_key = "8b5037cf50aaae70f4501bb99f4d3e39"
port = 8000

class handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/wta":
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()
            try:
                host = ".".join(["api", "the-odds-api", "com"])
                base = "https://" + host + "/v4/sports/"
                req = urllib.request.urlopen(base + "?apiKey=" + api_key, timeout=10)
                sports = json.loads(req.read().decode("utf-8"))
                wta = [s for s in sports if "tennis_wta" in s.get("key", "") and s.get("active")]
                
                games_out = []
                for sp in wta:
                    odds_url = base + sp["key"] + "/odds/?apiKey=" + api_key + "&regions=eu,uk,us&markets=h2h"
                    oreq = urllib.request.urlopen(odds_url, timeout=10)
                    games = json.loads(oreq.read().decode("utf-8"))
                    for g in games:
                        bm = g.get("bookmakers", [])
                        if bm and bm[0].get("markets"):
                            out = bm[0]["markets"][0].get("outcomes", [])
                            if len(out) >= 2:
                                games_out.append({
                                    "tour": sp["title"].lower(),
                                    "time": g.get("commence_time", ""),
                                    "bookie": bm[0]["title"].lower(),
                                    "p1": out[0]["name"].lower(),
                                    "p2": out[1]["name"].lower(),
                                    "k1": out[0]["price"],
                                    "k2": out[1]["price"]
                                })
                self.wfile.write(json.dumps({"ok": True, "games": games_out}).encode("utf-8"))
            except Exception as e:
                self.wfile.write(json.dumps({"ok": False, "error": str(e)}).encode("utf-8"))
        else:
            super().do_GET()

with socketserver.TCPServer(("", port), handler) as httpd:
    print("сервер запущен: http://localhost:8000/indexBET.html")
    httpd.serve_forever()
