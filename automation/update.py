"""Strict vacancy publisher: only employer-approved structured JSON feeds with dates."""
import datetime as dt
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
TODAY=dt.datetime.now(dt.timezone.utc).date()
SOURCES=ROOT/'automation/sources.json'
ARCHIVE=ROOT/'automation/published.json'
DATA=ROOT/'opportunities.js'
TYPES={'PhD','Postdoc','Faculty','Scholarship','Research job','Grant'}
REGIONS={'Africa','Europe','Americas','Asia-Pacific','Global'}
KEYWORDS=re.compile(r'agricultur|agronom|crop|plant|soil|food system|food scien|forestr|agroforest|climat|environment|ecolog|biodivers|conservat|bioscien|biolog|biotech|genetic|microbiolog|livestock|animal scien|fisher|sustainab|rural develop|agricultural econom',re.I)

def host(url):
    p=urllib.parse.urlsplit(url)
    return p.hostname.lower() if p.scheme=='https' and p.hostname else ''

def get_json(url):
    if not host(url):raise ValueError('HTTPS required')
    request=urllib.request.Request(url,headers={'User-Agent':'JobsAndFellowships/1.0 (verified vacancy directory)'})
    with urllib.request.urlopen(request,timeout=20) as response:
        raw=response.read(1_000_001)
    if len(raw)>1_000_000:raise ValueError('Response too large')
    return json.loads(raw)

def validate(item,source):
    # Publication requires an explicit future closing date from a trusted structured source.
    try:
        title=str(item['title']).strip()
        url=str(item['official_url']).strip()
        deadline=dt.date.fromisoformat(str(item['deadline']))
        domain=host(url)
        allowed=[d.lower() for d in source['allowed_employer_domains']]
        if not domain or not any(domain==d or domain.endswith('.'+d) for d in allowed):return None
        if not TODAY<=deadline<=TODAY+dt.timedelta(days=365):return None
        if item.get('status')!='open':return None
        kind=item['type']
        region=item['region']
        if kind not in TYPES or region not in REGIONS:return None
        desc=str(item.get('description','')).strip()
        if not title or not KEYWORDS.search(title+' '+desc):return None
        if len(title)>180 or len(desc)>700:return None
        return {'title':title,'type':kind,'institution':str(item['institution'])[:120],
                'location':str(item.get('location','See source'))[:100],'region':region,
                'deadline':deadline.isoformat(),'description':desc[:280] or 'See official employer posting for full details.',
                'url':url,'sponsored':False,'source':source['name'], 'verified_on':TODAY.isoformat()}
    except (KeyError,ValueError,TypeError):return None

def main():
    sources=json.loads(SOURCES.read_text())
    old=json.loads(ARCHIVE.read_text()) if ARCHIVE.exists() else []
    # Never carry forward listings after their confirmed deadline.
    current=[]
    for x in old:
        try:
            if dt.date.fromisoformat(x['deadline'])>=TODAY:current.append(x)
        except (ValueError,KeyError):pass
    found={x['url']:x for x in current}
    successful=0
    authoritative_urls=set()
    authoritative_sources=set()
    for source in sources:
        if not source.get('enabled',False):continue
        if not source.get('permission_confirmed',False):
            print('Skipping source without confirmed syndication permission:',source.get('name'))
            continue
        try:
            entries=get_json(source['feed_url'])
            if not isinstance(entries,list):raise ValueError('Expected a JSON list')
            accepted=0
            for raw in entries[:150]:
                if not isinstance(raw,dict):continue
                x=validate(raw,source)
                if x:
                    found[x['url']]=x
                    accepted+=1
            successful+=1
            if source.get('complete_snapshot') is True:
                authoritative_sources.add(source['name'])
                authoritative_urls.update(x['official_url'] for x in entries if isinstance(x,dict) and isinstance(x.get('official_url'),str) and x.get('status')=='open')
            print(source['name'],':',accepted,'eligible entries')
        except Exception as exc:
            print('Feed error:',source.get('name'),type(exc).__name__,str(exc)[:160])
    # A successful authoritative complete snapshot can remove vacancies closed early.
    # A failed source is never used to infer closure.
    if authoritative_sources:
        found={url:x for url,x in found.items() if x.get('source') not in authoritative_sources or url in authoritative_urls}
    listings=sorted(found.values(),key=lambda x:(x['deadline'],x['title']))[:100]
    ARCHIVE.write_text(json.dumps(listings,ensure_ascii=False,indent=2)+'\n')
    DATA.write_text('// Verified structured feeds only; check employer pages before applying.\nconst opportunities = '+json.dumps(listings,ensure_ascii=False,indent=2)+';\n')
    print('Active listings:',len(listings),'Successful sources:',successful)

if __name__=='__main__':main()
