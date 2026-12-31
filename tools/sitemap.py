"""Refresh lastmod only for pages whose published HTML changed."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import re
from xml.etree import ElementTree as ET


def update_sitemap(root):
    path = root / "sitemap.xml"
    xml = path.read_text(encoding="utf-8")
    today = datetime.now(timezone.utc).date().isoformat()
    pages = {"https://gregory-bondarenko.ru/": "index.html",
             "https://gregory-bondarenko.ru/en/": "en/index.html"}

    def refresh(match):
        entry = match.group()
        url = re.search(r"<loc>(.*?)</loc>", entry)[1]
        if url not in pages:
            return entry
        content = (root / pages[url]).read_text(encoding="utf-8")
        digest = sha256(content.encode("utf-8")).hexdigest()
        marker = f"<!-- html-sha256: {digest} -->"
        if marker in entry:
            return entry
        return re.sub(r"<lastmod>[^<]+</lastmod>(?: <!-- html-sha256: [a-f0-9]+ -->)?",
                      f"<lastmod>{today}</lastmod> {marker}", entry)

    updated = re.sub(r"<url>.*?</url>", refresh, xml, flags=re.S)
    ET.fromstring(updated)
    if updated != xml:
        path.write_text(updated, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    update_sitemap(Path(__file__).resolve().parents[1])
