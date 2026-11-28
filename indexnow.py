"""Tell search engines that support IndexNow (Bing, Yandex, Seznam, Naver...) to recrawl the site.

Run after a change is live on Vercel:  python indexnow.py
It submits every URL in sitemap.xml. Google does not support IndexNow; Google
rereads sitemap.xml on its own (the <lastmod> dates tell it what changed).
"""
import glob
import json
import os
import re
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
HOST = "tziunei-derech.vercel.app"


def main():
    key_files = [f for f in glob.glob(os.path.join(ROOT, "*.txt")) if re.fullmatch(r"[0-9a-f]{32}\.txt", os.path.basename(f))]
    key = os.path.basename(key_files[0])[:-4]
    sitemap = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    urls = re.findall(r"<loc>([^<]+)</loc>", sitemap)
    body = json.dumps({"host": HOST, "key": key, "keyLocation": f"https://{HOST}/{key}.txt",
                       "urlList": urls}).encode("utf-8")
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        print("IndexNow:", resp.status, "-", len(urls), "URLs submitted")


if __name__ == "__main__":
    main()
