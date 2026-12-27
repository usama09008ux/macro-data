import sys,io,time,json
sys.path.insert(0,'.')
from urllib.parse import quote
from datetime import datetime,timezone
import requests,feedparser
from fetch_news import HEADERS,entry_dt_utc
g=lambda q:"https://news.google.com/rss/search?q="+quote(q)+"&hl=en-US&gl=US&ceid=US:en"
C={
"kitco/news 2d":g("site:kitco.com/news when:2d"),"kitco/news 3d":g("site:kitco.com/news when:3d"),"kitco/news 4d":g("site:kitco.com/news when:4d"),"kitco/news 5d":g("site:kitco.com/news when:5d"),
"fxs 2d":g("site:fxstreet.com when:2d"),"fxs 4d":g("site:fxstreet.com when:4d"),"fxs n+a 2d":g("site:fxstreet.com/news OR site:fxstreet.com/analysis when:2d"),"fxs 7d":g("site:fxstreet.com when:7d"),
"xauusd 1d":g("\"XAU/USD\" OR XAUUSD when:1d"),"xauusd 2d":g("\"XAU/USD\" OR XAUUSD when:2d"),
"eia 2d":g("EIA crude inventories OR \"crude stocks\" when:2d"),
}
now=datetime.now(timezone.utc);out=[]
for n,u in C.items():
    try:
        r=requests.get(u,headers=HEADERS,timeout=20); e=feedparser.parse(io.BytesIO(r.content)).entries
        a=sorted((now-d).total_seconds()/3600 for d in map(entry_dt_utc,e) if d)
        s=sorted(e,key=lambda x:entry_dt_utc(x) or datetime(2000,1,1,tzinfo=timezone.utc),reverse=True)
        out.append(f"\n## {n} | HTTP {r.status_code} | items {len(e)} | newest {a[0]:.1f}h | <24h {sum(x<24 for x in a)}" if a else f"\n## {n} | HTTP {r.status_code} | items {len(e)}")
        out+=[ "   - "+x.get('title','')[:120] for x in s[:9]]
    except Exception as x: out.append(f"\n## {n} | {type(x).__name__}")
    time.sleep(1)
open('_t/result.txt','w').write("\n".join(out))
