"""Fetch a single public CN document or serve the local FTO Studio."""
import argparse
import datetime
import json
import re
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import requests
from bs4 import BeautifulSoup


def document(number):
    if not re.fullmatch(r"CN\d{5,12}[ABCUY]\d?", number):
        raise ValueError("请填写完整的 CN 公开号及文献种类代码")
    url = f"https://patents.google.com/patent/{number}/zh"
    res = requests.get(url, timeout=(6, 25), allow_redirects=False)
    res.raise_for_status()
    soup = BeautifulSoup(res.content, "html.parser")
    pub = soup.select_one('[itemprop="publicationNumber"]')
    if res.status_code != 200 or not pub or pub.get_text(strip=True) != number:
        raise ValueError("返回的文献号不一致，请核对号码或手动导入")
    rows = []
    for kind, selector in (("权项", "section[itemprop=claims] .claim[num]"),
                           ("段落", "section[itemprop=description] .description-paragraph[num]")):
        for element in soup.select(selector):
            value = " ".join(element.stripped_strings)
            if value:
                rows.append(dict(label=kind + element["num"], text=value))
    if not rows or not rows[0]["label"].startswith("权项"):
        raise ValueError("来源没有可识别的权项，需人工核对")
    title = soup.select_one("[itemprop=title]")
    stamp = soup.select_one('[itemprop="publicationDate"]')
    published = (stamp.get("content") or stamp.get_text(strip=True)) if stamp else None
    return dict(number=number, publication_date=published, title=title.get_text(strip=True) if title else "",
                source=url, retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                rows=rows)


class Studio(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, body, mime="application/json", code=200):
        self.send_response(code)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/" or self.headers.get("Host") != self.server.local:
            return self.send_error(404)
        self.send(self.server.page, "text/html")

    def do_POST(self):
        if (self.path != "/cn" or self.headers.get("Host") != self.server.local
                or self.headers.get("Origin") != "http://" + self.server.local
                or self.headers.get("X-Studio") != "cn"):
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 1 <= size <= 20:
                raise ValueError("无效长度")
            obj = document(self.rfile.read(size).decode("ascii"))
            self.send(json.dumps(obj).encode())
        except (ValueError, requests.RequestException) as exc:
            msg = str(exc) if isinstance(exc, ValueError) else "来源不可用，请稍后重试或手动导入"
            self.send(json.dumps({"error": msg}).encode(), code=400)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("number", nargs="?")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if args.number:
        result = document(args.number.upper())
        with open(result["number"] + ".json", "x", encoding="utf-8") as output:
            json.dump(result, output, ensure_ascii=False, indent=2)
    else:
        with HTTPServer(("127.0.0.1", 0), Studio) as server:
            server.page = (Path(__file__).resolve().parents[1] / "assets/FTO-Studio.html").read_bytes()
            server.local = f"127.0.0.1:{server.server_port}"
            local_url = "http://" + server.local + "/"
            print(local_url, flush=True)
            if not args.no_browser:
                webbrowser.open(local_url)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
