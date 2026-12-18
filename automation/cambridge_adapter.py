"""Review Cambridge RSS + official detail pages; NEVER auto-publish.
Uses only Python standard library. Writes a JSON report with explicit evidence flags.
"""
import datetime as dt
import html
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

BASE='https://www.jobs.cam.ac.uk'
FEED=BASE+'/job/?category=2&format=rss'
TODAY=dt.datetime.now(dt.timezone.utc).date()
OUT=Path(__file__).resolve().parent/'cambridge_review_enhanced.json'
TOPICS=re.compile(r'agricultur|agronom|farm|plant|soil|ecolog|environment|climat|bioscien|biolog|microbiolog|food|forest|conservat|biodivers|genom|sustainab|zoolog|rural',re.I)
DATE_PATTERN=re.compile(r'(?:closing date|closing on|applications close|application deadline|apply by|closes(?: on)?)\s*[:\-]?\s*(\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+\s+20\d{2}|20\d{2}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/20\d{2})',re.I)
class Visible(HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.skip=0
 def handle_starttag(self,tag,attrs):
  if tag in ('script','style','noscript'):self.skip+=1
 def handle_endtag(self,tag):
  if tag in ('script','style','noscript') and self.skip:self.skip-=1
 def handle_data(self,data):
  if not self.skip:self.parts.append(data)
def clean(value):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',value or ''))).strip()
def fetch(url):
 p=urllib.parse.urlsplit(url)
 if p.scheme!='https' or p.hostname!='www.jobs.cam.ac.uk':raise ValueError('Non-Cambridge URL rejected')
 req=urllib.request.Request(url,headers={'User-Agent':'JobsAndFellowships/1.0 (research vacancy review)'})
 with urllib.request.urlopen(req,timeout=20) as response:
  body=response.read(1_500_001)
 if len(body)>1_500_000:raise ValueError('Page too large')
 return body.decode('utf-8','replace')
def dates(text):
 found=[]
 for m in DATE_PATTERN.finditer(text):
  raw=re.sub(r'(\d)(st|nd|rd|th)\b',r'\1',m.group(1),flags=re.I)
  for fmt in ('%d %B %Y','%d %b %Y','%Y-%m-%d','%d/%m/%Y'):
   try:
    found.append(dt.datetime.strptime(raw,fmt).date().isoformat());break
   except ValueError:pass
 return sorted(set(found))
def main():
 feed=ET.fromstring(fetch(FEED));result=[]
 for item in feed.findall('.//item')[:100]:
  def value(tag):
   x=item.find(tag)
   return x.text.strip() if x is not None and x.text else ''
  title=clean(value('title'));desc=clean(value('description'));url=value('link')
  if not title or not TOPICS.search(title+' '+desc):continue
  p=urllib.parse.urlsplit(url)
  if p.scheme!='https' or p.hostname!='www.jobs.cam.ac.uk' or not p.path.startswith('/job/'):continue
  record={'title':title,'official_url':url,'source':'University of Cambridge','deadline':None,'status':'unverified','review_required':True,'publication_approved':False,'notes':[]}
  try:
   raw=fetch(url);parser=Visible();parser.feed(raw);visible=re.sub(r'\s+',' ',' '.join(parser.parts))
   candidates=dates(visible)
   if len(candidates)==1:
    record['deadline']=candidates[0]
    if dt.date.fromisoformat(candidates[0])<TODAY:record['status']='expired_by_date'
   elif len(candidates)>1:record['notes'].append('Multiple closing-date candidates; manual review needed: '+', '.join(candidates))
   else:record['notes'].append('No reliably formatted closing date on detail page')
   if re.search(r'vacancy (?:has )?closed|applications (?:are )?closed|no longer accepting applications',visible,re.I):record['status']='possibly_closed'
   record['page_accessible']=True
  except Exception as exc:
   record['page_accessible']=False;record['notes'].append('Detail page check failed: '+type(exc).__name__)
  record['notes'].append('Accessible page and future deadline do not prove applications are open; syndication permission unconfirmed')
  result.append(record)
  time.sleep(.2)
 OUT.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
 print('Reviewed:',len(result),'deadline found:',sum(bool(r['deadline']) for r in result),'expired:',sum(r['status']=='expired_by_date' for r in result))
 print('No jobs published. Review artifact:',OUT)
if __name__=='__main__':main()
