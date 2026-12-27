"""Tells Bing and the other IndexNow search engines about new, changed or deleted pages.
Usage: notify_search_engines.py <commit before> <commit after>"""
import glob, json, os, re, subprocess, sys, time, urllib.error, urllib.request
from urllib.parse import quote
HOST = "maleiconic.com"
BASE = f"https://{HOST}/"
git = lambda *a: subprocess.check_output(["git", *a], text=True)
key = next(os.path.basename(p)[:-4] for p in glob.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}\.txt", p))
before, after = (sys.argv[1:] + ["", ""])[:2]
listed = re.findall(r"<loc>(.*?)</loc>", open("sitemap.xml", encoding="utf-8").read())

def fetch(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (maleiconic sitemap updater)", "Cache-Control": "no-cache"})
        return urllib.request.urlopen(req, timeout=30).read()
    except urllib.error.HTTPError as e:
        return e.code

try:
    changes = [l.split("\t") for l in git("diff", "--no-renames", "--name-status", before, after).splitlines()]
except (subprocess.CalledProcessError, ValueError):
    changes = None
if changes is None or ["A", key + ".txt"] in changes:
    urls, check = listed, key + ".txt"          # first run or started by hand: send every page
else:
    urls, check = [], None
    for status, f in changes:
        if not f.endswith(".html"):
            continue
        u = BASE + ("" if f == "index.html" else quote(f))
        if status == "D" or u in listed:
            urls.append(u)
            if status != "D":
                check = f
if not urls:
    print("No pages to send"); sys.exit(0)
if check:                                        # wait until the new version is really live
    want = open(check, "rb").read()
    for i in range(40):
        if fetch(f"{BASE}{'' if check == 'index.html' else quote(check)}?t={int(time.time())}") == want:
            print("Live:", check); break
        time.sleep(15)
    else:
        print("Page is not live yet; sending anyway")
else:
    time.sleep(120)
body = json.dumps({"host": HOST, "key": key, "keyLocation": f"{BASE}{key}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
try:
    print("IndexNow answered", urllib.request.urlopen(req, timeout=60).status, "for", len(urls), "page(s)")
except urllib.error.HTTPError as e:
    print("IndexNow refused:", e.code, e.read()[:500]); sys.exit(1)
