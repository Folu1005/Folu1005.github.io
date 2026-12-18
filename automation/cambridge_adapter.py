"""Cambridge RSS inspection only. Never publishes unverified jobs."""
import datetime as dt
import html
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FEED='https://www.jobs.cam.ac.uk/job/?category=2&format=rss'
TOPIC=re.compile(r'agricultur|agronom|plant|soil|ecolog|environment|climat|bioscien|biolog|microbiolog|food|forestr|conservat|biodivers|genetic|sustainab',re.I)
DATE=re.compile(r'(?:closing date|closes|application deadline|apply by)\s*[:\-]?\s*(\d{1,2}\s+[A-Za-z]+\s+20\d{2}|20\d{2}-\d{2}-\d{2})',re.I)
def clean(s):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s or ''))).strip()
def deadline(s):
 m=DATE.search(s)
 if m:
  for fmt in ('%d %B %Y','%d %b %Y','%Y-%m-%d'):
   try:return dt.datetime.strptime(m.group(1),fmt).date().isoformat()
   except ValueError:pass
 return None
def main():
 req=urllib.request.Request(FEED,headers={'User-Agent':'JobsAndFellowships/1.0'})
 with urllib.request.urlopen(req,timeout=25) as response:raw=response.read(1000001)
 if len(raw)>1000000:raise ValueError('Feed too large')
 root=ET.fromstring(raw);results=[]
 for item in root.findall('.//item')[:100]:
  def value(tag):
   x=item.find(tag)
   return x.text.strip() if x is not None and x.text else ''
  title=clean(value('title'));desc=clean(value('description'));url=value('link')
  if title and url.startswith('https://www.jobs.cam.ac.uk/') and TOPIC.search(title+' '+desc):
   results.append({'title':title,'official_url':url,'deadline':deadline(desc),'status':'unverified','review_required':True,'description':desc[:250]})
 output=ROOT/'automation/cambridge_review.json'
 output.write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
 print('Candidates:',len(results),'with stated deadline:',sum(bool(x['deadline']) for x in results))
 print('No jobs published. Permission and open status must be verified separately.')
if __name__=='__main__':main()
