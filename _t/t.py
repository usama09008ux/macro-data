import sys,io,time,json
sys.path.insert(0,'.')
from urllib.parse import quote
from datetime import datetime,timezone
import requests,feedparser
from fetch_news import HEADERS,entry_dt_utc
g=lambda q:"https://news.google.com/rss/search?q="+quote(q)+"&hl=en-US&gl=US&ceid=US:en"
C={
"OLD fx_news":"https://www.fxstreet.com/rss/news","OLD yahoo":"https://finance.yahoo.com/news/rssindex","OLD eia":"https://www.eia.gov/rss/todayinenergy.xml",
"OLD kitco":"https://news.google.com/rss/search?q=site%3Akitco.com%2Fnews+when%3A1d&hl=en-US&gl=US&ceid=US%3Aen",
"g kitco 1d":g("site:kitco.com when:1d"),"g kitco 3d":g("site:kitco.com when:3d"),"g kitco/news 7d":g("site:kitco.com/news when:7d"),"g Kitco News src 3d":g("source:\"Kitco News\" gold when:3d"),
"g fxstreet 1d":g("site:fxstreet.com when:1d"),"g fxstreet/news 1d":g("site:fxstreet.com/news when:1d"),"g fxstreet/analysis 3d":g("site:fxstreet.com/analysis when:3d"),
"g eia 7d":g("site:eia.gov when:7d"),"g EIA crude 2d":g("EIA crude inventories when:2d"),"g EIA crude 7d":g("EIA crude inventories when:7d"),
"g xau 1d":g("\"XAU/USD\" OR \"spot gold\" when:1d"),
"cnbc economy":"https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=20910258","cnbc finance":"https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664","cnbc top":"https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=100003114",
"yahoo topstories":"https://finance.yahoo.com/rss/topstories",
"g yahoo fin 1d":g("site:finance.yahoo.com markets when:1d"),
}
now=datetime.now(timezone.utc);out=[]
for n,u in C.items():
    try:
        r=requests.get(u,headers=HEADERS,timeout=20); e=feedparser.parse(io.BytesIO(r.content)).entries
        a=sorted((now-d).total_seconds()/3600 for d in map(entry_dt_utc,e) if d)
        s=sorted(e,key=lambda x:entry_dt_utc(x) or datetime(2000,1,1,tzinfo=timezone.utc),reverse=True)
        out.append(f"\n## {n} | HTTP {r.status_code} | items {len(e)} | newest {a[0]:.1f}h | <24h {sum(x<24 for x in a)}" if a else f"\n## {n} | HTTP {r.status_code} | items {len(e)}")
        out+=[ "   - "+x.get('title','')[:120] for x in s[:7]]
    except Exception as x: out.append(f"\n## {n} | {type(x).__name__}")
    time.sleep(1)
open('_t/result.txt','w').write("\n".join(out))
