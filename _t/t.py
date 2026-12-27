import sys,io,time
sys.path.insert(0,'.')
from datetime import datetime,timezone
import requests,feedparser
from fetch_news import HEADERS,entry_dt_utc
I="https://www.investing.com/rss/"; C="https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id="
L='''bloomberg_commod|https://feeds.bloomberg.com/commodities/news.rss
bloomberg_politics|https://feeds.bloomberg.com/politics/news.rss
ft_fed|https://www.ft.com/federal-reserve?format=rss
ft_usrates|https://www.ft.com/us-interest-rates?format=rss
ft_commodities|https://www.ft.com/commodities?format=rss
ft_centralbanks|https://www.ft.com/central-banks?format=rss
ft_treasuries|https://www.ft.com/us-treasury-bonds?format=rss
ft_iran|https://www.ft.com/iran?format=rss
bis_speeches|https://www.bis.org/doclist/cbspeeches.rss
bis_press|https://www.bis.org/doclist/all_pressrels.rss
imf_news|https://www.imf.org/en/News/RSS?Language=ENG
whitehouse_actions|https://www.whitehouse.gov/presidential-actions/feed/
whitehouse_news|https://www.whitehouse.gov/news/feed/
ustr|https://ustr.gov/rss.xml
cftc_press|https://www.cftc.gov/RSS/RSSGP/rssgp.xml
nyfed_press|https://www.newyorkfed.org/xml/feeds/press_release.xml
dallasfed_releases|https://www.dallasfed.org/rss/releases.xml
dallasfed_speeches|https://www.dallasfed.org/rss/speeches.xml
sffed|https://www.frbsf.org/feed/
sffed_econletter|https://www.frbsf.org/research-and-insights/publications/economic-letter/feed/
clevelandfed|https://www.clevelandfed.org/rss
chicagofed|https://www.chicagofed.org/rss
richmondfed|https://www.richmondfed.org/rss/speeches
bostonfed|https://www.bostonfed.org/feeds/news.xml
philfed|https://www.philadelphiafed.org/rss/news
kcfed|https://www.kansascityfed.org/rss/
atl_speeches|https://www.atlantafed.org/rss/speeches
axios|https://api.axios.com/feed/
axios_econ|https://api.axios.com/feed/economy
politico_econ|https://rss.politico.com/economy.xml
thehill_fin|https://thehill.com/business/feed/
npr_econ|https://feeds.npr.org/1017/rss.xml
abc_business|https://abcnews.go.com/abcnews/moneyheadlines
cbs_money|https://www.cbsnews.com/latest/rss/moneywatch
nyt_business|https://rss.nytimes.com/services/xml/rss/nyt/Business.xml
nyt_mideast|https://rss.nytimes.com/services/xml/rss/nyt/MiddleEast.xml
bbc_mideast|https://feeds.bbci.co.uk/news/world/middle_east/rss.xml
nikkei|https://asia.nikkei.com/rss/feed/nar
scmp_economy|https://www.scmp.com/rss/318421/feed
scmp_wgc|https://www.scmp.com/rss/522194/feed
moneymetals|https://www.moneymetals.com/rss/news
moneymetals2|https://www.moneymetals.com/news/feed
usagold|https://www.usagold.com/feed/
sprottmoney|https://www.sprottmoney.com/blog/feed
sprott|https://sprott.com/rss/insights/
lbma|https://www.lbma.org.uk/rss
usfunds|https://www.usfunds.com/feed/
schiffgold|https://www.schiffgold.com/feed/
metalsfocus|https://www.metalsfocus.com/feed/
snbchf_gold|https://snbchf.com/feed/
goldbroker_tm|https://goldbroker.com/author/goldbroker-tm.rss
northernminer|https://www.northernminer.com/feed/
miningweekly_gold|https://www.miningweekly.com/page/gold/feed
incrementum|https://ingoldwetrust.report/feed/?lang=en
mufg|https://www.mufgresearch.com/feed/
nordea|https://corporate.nordea.com/research/rss
wellsfargo|https://wellsfargo.bluematrix.com/links2/rss/economics
forexcom|https://www.forex.com/en-us/news-and-analysis/rss/
ig|https://www.ig.com/uk/news-and-trade-ideas/rss
forexfactory_news|https://www.forexfactory.com/rss.php
fxnewsgroup|https://fxnewsgroup.com/feed/
economies|https://www.economies.com/rss
leaprate|https://www.leaprate.com/feed/
conf_board|https://www.conference-board.org/rss/press-releases
cnbc_politics|https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000113
cnbc_energy|https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=19836768
inv_goldnews|https://www.investing.com/rss/news_301.rss
inv_breaking|https://www.investing.com/rss/news_285.rss
bea_all|https://apps.bea.gov/rss/rss.xml
eia_wpsr|https://www.eia.gov/petroleum/supply/weekly/rss.xml
opec|https://www.opec.org/opec_web/en/pressreleases.rss
fed_h15|https://www.federalreserve.gov/feeds/h15.xml'''
now=datetime.now(timezone.utc);out=[]
for l in L.split('\n'):
    n,u=l.split('|',1)
    try:
        r=requests.get(u,headers=HEADERS,timeout=12); e=feedparser.parse(io.BytesIO(r.content)).entries
        D=[(entry_dt_utc(x),x) for x in e]; D=sorted([d for d in D if d[0]],key=lambda d:d[0],reverse=True)
        a=[(now-d[0]).total_seconds()/3600 for d in D]
        body=sum(len(x.get('summary','') or '') for x in e)//max(1,len(e))
        out.append(f"\n## {n} | {r.status_code} | items {len(e)} | "+(f"newest {a[0]:.0f}h | <3d {sum(x<72 for x in a)} | <7d {sum(x<168 for x in a)} | body {body}" if a else "no date"))
        out+=["   - "+(x.get('title','') or '')[:110] for x in ([d[1] for d in D] or e)[:6]]
    except Exception as x: out.append(f"\n## {n} | {type(x).__name__}")
    time.sleep(0.7 if 'google' not in u else 6)
open('_t/result.txt','w').write("\n".join(out))
