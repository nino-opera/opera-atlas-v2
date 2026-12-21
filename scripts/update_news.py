import json, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse
p=Path("live-news.json")
old=json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
req=urllib.request.Request("https://operawire.com/feed/",headers={"User-Agent":"OperaAtlas/2.0 RSS reader"})
with urllib.request.urlopen(req,timeout=30) as response:
    root=ET.fromstring(response.read(4000000))
items={}
for node in root.findall("./channel/item"):
    title=node.findtext("title","").strip()
    link=node.findtext("link","").strip()
    if not title or urlparse(link).hostname not in ("operawire.com","www.operawire.com"): continue
    try: date=parsedate_to_datetime(node.findtext("pubDate","")).isoformat()
    except (ValueError,TypeError): continue
    items[link]={"title":title,"url":link,"date":date,"source":"OperaWire"}
if not items: raise RuntimeError("No valid RSS items; preserving archive")
for item in old: items.setdefault(item["url"],item)
p.write_text(json.dumps(sorted(items.values(),key=lambda x:x["date"],reverse=True)[:60],ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
