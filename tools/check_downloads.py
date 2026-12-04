"""Downloads every mirror of the items whose label matches a pattern and checks
the md5 the downloads page lists. Reads DumpItems' JSON lines on stdin.

usage: java ... DumpItems URL | python3 check_downloads.py "scripts|update"
"""
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 14) UminekoInstaller/1.0"}


def resolve(url):
    if re.search(r"disk\.yandex\.|yadi\.sk|disk\.360\.yandex\.", url):
        api = ("https://cloud-api.yandex.net/v1/disk/public/resources/download?public_key="
               + urllib.parse.quote(url, safe=""))
        with urllib.request.urlopen(urllib.request.Request(api, headers=UA), timeout=60) as r:
            return json.load(r)["href"]
    m = re.search(r"(?:/d/|[?&]id=)([\w-]{10,})", url)
    if "drive.google.com" in url and m:
        return "https://drive.usercontent.google.com/download?id=%s&export=download&confirm=t" % m.group(1)
    m = re.search(r"pixeldrain\.com/u/([\w-]+)", url)
    if m:
        return "https://pixeldrain.com/api/file/%s?download" % m.group(1)
    return url


pattern = re.compile(sys.argv[1], re.I)
for line in sys.stdin:
    item = json.loads(line)
    print("\n### %s\n    md5=%s supported=%s ticked=%s urls=%d"
          % (item["label"], item["md5"], item["supported"], item["selected"], len(item["urls"])))
    if not pattern.search(item["label"]):
        continue
    for i, url in enumerate(item["urls"], 1):
        try:
            real = resolve(url)
            with urllib.request.urlopen(urllib.request.Request(real, headers=UA), timeout=120) as r:
                ctype = r.headers.get("Content-Type")
                disp = r.headers.get("Content-Disposition")
                h = hashlib.md5()
                size = 0
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    h.update(chunk)
                    size += len(chunk)
            ok = item["md5"] and h.hexdigest() == item["md5"]
            print("    mirror %d %s\n      -> HTTP ok, type=%s, size=%d, name=%s, md5=%s %s"
                  % (i, url, ctype, size, disp, h.hexdigest(), "MATCH" if ok else "MISMATCH"))
        except Exception as e:
            print("    mirror %d %s\n      -> FAILED: %r" % (i, url, e))
