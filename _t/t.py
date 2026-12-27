import sys,io,time
sys.path.insert(0,'.')
from datetime import datetime,timezone
import requests,feedparser
from fetch_news import HEADERS,entry_dt_utc
I="https://www.investing.com/rss/"; C="https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id="
L='''mining_gold|https://www.mining.com/commodity/gold/feed/
bullionvault|https://www.bullionvault.com/gold-news/rss.xml
bullionvault2|https://www.bullionvault.com/gold-news/rss
wgc|https://www.gold.org/rss
goldbroker|https://goldbroker.com/news.rss
goldseek|https://goldseek.com/rss.xml
goldsilver|https://goldsilver.com/feed/
gata|https://www.gata.org/rss.xml
fxempire_news|https://www.fxempire.com/api/v1/en/articles/rss/news
fxempire_forecasts|https://www.fxempire.com/api/v1/en/articles/rss/forecasts
dailyforex_news|https://www.dailyforex.com/rss/forexnews.xml
dailyforex_tech|https://www.dailyforex.com/rss/technicalanalysis.xml
dailyforex_fund|https://www.dailyforex.com/rss/fundamentalanalysis.xml
financialjuice|https://www.financialjuice.com/feed.ashx?xy=rss
babypips|https://www.babypips.com/feed.rss
forexcrunch|https://www.forexcrunch.com/feed/
bloomberg_markets|https://feeds.bloomberg.com/markets/news.rss
bloomberg_economics|https://feeds.bloomberg.com/economics/news.rss
ft_markets|https://www.ft.com/markets?format=rss
ft_gold|https://www.ft.com/gold?format=rss
ft_currencies|https://www.ft.com/currencies?format=rss
ft_usecon|https://www.ft.com/us-economy?format=rss
nyt_economy|https://rss.nytimes.com/services/xml/rss/nyt/Economy.xml
economist_fin|https://www.economist.com/finance-and-economics/rss.xml
guardian_econ|https://www.theguardian.com/business/economics/rss
cnbc_bonds|'''+C+'''15839069
cnbc_top|'''+C+'''100003114
inv_forex|'''+I+'''news_1.rss
inv_econ_ind|'''+I+'''news_95.rss
inv_economy|'''+I+'''news_14.rss
inv_cb|'''+I+'''central_banks.rss
inv_metals|'''+I+'''commodities_Metals.rss
inv_fx_analysis|'''+I+'''forex.rss
inv_bonds|'''+I+'''bonds.rss
il_centralbank|https://investinglive.com/feed/centralbank/
il_technical|https://investinglive.com/feed/technicalanalysis/
il_news|https://investinglive.com/feed/news/
fed_all|https://www.federalreserve.gov/feeds/press_all.xml
fed_testimony|https://www.federalreserve.gov/feeds/testimony.xml
liberty_street|https://libertystreeteconomics.newyorkfed.org/feed/
atl_gdpnow|https://www.atlantafed.org/rss/GDPNow
atl_macroblog|https://www.atlantafed.org/rss/macroblog
fredblog|https://fredblog.stlouisfed.org/feed/
stl_ontheecon|https://www.stlouisfed.org/rss/page%20resources/publications/blog-entries
census|https://www.census.gov/economic-indicators/indicator.xml
td_announced|https://www.treasurydirect.gov/TA_WS/securities/announced/rss
td_auctioned|https://www.treasurydirect.gov/TA_WS/securities/auctioned/rss
bls_cpi|https://www.bls.gov/feed/cpi.rss
calculatedrisk|https://www.calculatedriskblog.com/feeds/posts/default?alt=rss
saxo|https://www.home.saxo/en-gb/insights/rss
marketwatch_pulse|https://feeds.content.dowjones.io/public/rss/mw_marketpulse
seekingalpha_gold|https://seekingalpha.com/tag/gold.xml
reuters_gold_g|https://news.google.com/rss/search?q=site%3Areuters.com+gold+prices+when%3A3d&hl=en-US&gl=US&ceid=US:en
reuters_dollar_g|https://news.google.com/rss/search?q=site%3Areuters.com+dollar+when%3A3d&hl=en-US&gl=US&ceid=US:en
dxy_g|https://news.google.com/rss/search?q=%22dollar+index%22+OR+DXY+when%3A1d&hl=en-US&gl=US&ceid=US:en'''
now=datetime.now(timezone.utc);out=[]
for l in L.split('\n'):
    n,u=l.split('|',1)
    try:
        r=requests.get(u,headers=HEADERS,timeout=20); e=feedparser.parse(io.BytesIO(r.content)).entries
        D=[(entry_dt_utc(x),x) for x in e]; D=sorted([d for d in D if d[0]],key=lambda d:d[0],reverse=True)
        a=[(now-d[0]).total_seconds()/3600 for d in D]
        body=sum(len(x.get('summary','') or '') for x in e)//max(1,len(e))
        out.append(f"\n## {n} | {r.status_code} | items {len(e)} | "+(f"newest {a[0]:.0f}h | <3d {sum(x<72 for x in a)} | <7d {sum(x<168 for x in a)} | body {body}" if a else "no date"))
        out+=["   - "+(x.get('title','') or '')[:110] for x in ([d[1] for d in D] or e)[:6]]
    except Exception as x: out.append(f"\n## {n} | {type(x).__name__}")
    time.sleep(1.5 if 'google' not in u else 6)
open('_t/result.txt','w').write("\n".join(out))
