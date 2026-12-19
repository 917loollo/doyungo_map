#!/usr/bin/env python3
# 사용법: python3 bus-proxy.py  →  브라우저에서 http://localhost:8000/real-map.html 열기
# 서울 버스 API 키는 이 파일(서버 쪽)에서만 쓰여서 CORS 문제를 피하고 키도 페이지에 노출되지 않아요.
import http.server, json, os, re, urllib.error, urllib.parse, urllib.request
KEY = "1ae9f769eeaa64104fe689f0d485f115a1d3ae470064fb69593e1f3b45863eb0"
KAKAO_KEY = "25cf69cf006ad4edf754ed3bfc151cd3"
SUBWAY_KEY = "sample"  # 서울 열린데이터광장 지하철 실시간 키 (sample은 5건까지)
class H(http.server.SimpleHTTPRequestHandler):
    def reply(self, code, data, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        p = urllib.parse.urlsplit(self.path)
        if p.path.startswith("/bus/"):
            name = p.path[5:]
            if not re.fullmatch(r"[A-Za-z]+/[A-Za-z]+", name):
                self.send_error(400); return
            q = urllib.parse.parse_qsl(p.query) + [("ServiceKey", KEY)]
            url = "http://ws.bus.go.kr/api/rest/" + name + "?" + urllib.parse.urlencode(q)
            try:
                self.reply(200, urllib.request.urlopen(url, timeout=10).read(), "text/xml; charset=utf-8")
            except Exception as e:
                self.reply(502, str(e).encode(), "text/plain; charset=utf-8")
        elif p.path.startswith("/subway/"):
            name = p.path[8:]
            if not re.fullmatch(r"[%A-Za-z0-9._-]+", name):
                self.send_error(400); return
            url = "http://swopenapi.seoul.go.kr/api/subway/" + SUBWAY_KEY + "/json/realtimeStationArrival/0/10/" + name
            try:
                self.reply(200, urllib.request.urlopen(url, timeout=10).read(), "application/json; charset=utf-8")
            except Exception as e:
                self.reply(502, json.dumps({"message": str(e)}).encode(), "application/json; charset=utf-8")
        elif p.path.startswith("/kakao/"):
            name = p.path[7:]
            if name not in ("publictraffic", "walk", "bicycle"):
                self.send_error(400); return
            req = urllib.request.Request("https://dapi.kakao.com/v2/routing/" + name + "?" + p.query,
                                         headers={"Authorization": self.headers.get("Authorization") or ("KakaoAK " + KAKAO_KEY)})
            try:
                self.reply(200, urllib.request.urlopen(req, timeout=10).read(), "application/json; charset=utf-8")
            except urllib.error.HTTPError as e:
                self.reply(e.code, e.read(), "application/json; charset=utf-8")
            except Exception as e:
                self.reply(502, json.dumps({"message": str(e)}).encode(), "application/json; charset=utf-8")
        else:
            super().do_GET()
os.chdir(os.path.dirname(os.path.abspath(__file__)))
print("열기: http://localhost:8000/real-map.html")
http.server.ThreadingHTTPServer(("127.0.0.1", 8000), H).serve_forever()
