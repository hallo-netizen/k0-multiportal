"""Independent K-Multi LanguageTool 6.8 owner, fail closed without REAL jar.

Technical adapter only: a mocked invocation proves adapter behaviour, never
actual LanguageTool rules. One process for a batch; no old K0 import.
"""
from __future__ import annotations
import hashlib
import html
import json
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import tempfile

JAR_SHA256 = '2122882e800d312a0543d895c56c0a84a9bb131c9b9846efd8fc033129353ae8'
ENGINE='LanguageTool 6.8'

# Exact, independently documented sports term. This is the single LT owner
# decision, not a later editorial or release re-check.
OFFICIAL_SPECIALIST_TERMS = {
    'Blankbogen': 'https://www.dsb.de/bogensport/sport/wettkampfformate/modus-3d',
    'Instinktivbogen': 'https://www.dsb.de/bogensport/sport/wettkampfformate/modus-3d',
}


class LanguageBlocked(ValueError):pass

class VisibleReader(HTMLParser):
    TEXT_TAGS={'p','h2','h3','li','td','th','small'}
    IGNORED={'script','style','svg','noscript'}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[];self.content=[];self.parts=[];self.ignore=0
    def handle_starttag(self,tag,attrs):
        if tag in self.IGNORED:self.ignore+=1
        if tag in self.TEXT_TAGS:self.stack.append((tag,len(self.content)))
    def handle_endtag(self,tag):
        if tag in self.IGNORED:self.ignore=max(0,self.ignore-1)
        if self.stack and self.stack[-1][0]==tag:
            t,start=self.stack.pop()
            text=' '.join(''.join(self.content[start:]).split())
            if text:self.parts.append(text)
            del self.content[start:]
    def handle_data(self,data):
        if self.stack and not self.ignore:self.content.append(data)

def visible_text(article_html):
    r=VisibleReader();r.feed(article_html);r.close()
    return '\n\n'.join(r.parts)

def sha_bytes(x):return hashlib.sha256(x).hexdigest()

def check_language(jar,articles):
    """Real call if a pinned jar is supplied. Otherwise BLOCKED, never PASS."""
    path=Path(jar)
    if not path.is_file():raise LanguageBlocked('LT68_JAR_NOT_AVAILABLE')
    if sha_bytes(path.read_bytes())!=JAR_SHA256:raise LanguageBlocked('LT68_JAR_HASH_MISMATCH')
    if not isinstance(articles,list) or not articles:raise LanguageBlocked('EMPTY_KMULTI_ARTICLE_BATCH')
    blocks=[];offset=0
    for a in articles:
        if not isinstance(a,dict) or not isinstance(a.get('html'),str) or not a.get('article_id'):
            raise LanguageBlocked('INVALID_KMULTI_AUTHOR_ARTICLE')
        text=visible_text(a['html'])
        if not text:raise LanguageBlocked('ARTICLE_VISIBLE_TEXT_EMPTY')
        if blocks:offset+=2
        start=offset;offset+=len(text)
        blocks.append({'article_id':a['article_id'],'html_sha256':sha_bytes(a['html'].encode('utf-8')),
                       'start':start,'end':offset,'text':text})
    combined='\n\n'.join(r['text'] for r in blocks)
    with tempfile.TemporaryDirectory(prefix='kmulti-lt68-') as td:
        document=Path(td)/'kmulti-articles.txt'
        document.write_text(combined,encoding='utf-8')
        try:
            p=subprocess.run(['java','-Xmx1024m','-jar',str(path),'--json','-l','de-DE',str(document)],
                 text=True,capture_output=True,check=False,timeout=120)
        except (FileNotFoundError,subprocess.TimeoutExpired) as e:
            raise LanguageBlocked('LT68_EXECUTION_UNAVAILABLE') from e
    if p.returncode!=0:raise LanguageBlocked('LT68_EXECUTION_FAILED')
    try:result=json.loads(p.stdout)
    except (ValueError,TypeError) as e:raise LanguageBlocked('LT68_JSON_INVALID') from e
    findings=result.get('matches')
    if not isinstance(findings,list):raise LanguageBlocked('LT68_MATCH_LIST_MISSING')
    buckets=[[] for _ in blocks]
    recognized=[[] for _ in blocks]
    for match in findings:
        if not isinstance(match,dict):raise LanguageBlocked('LT68_MATCH_INVALID')
        off=match.get('offset');n=match.get('length')
        if not isinstance(off,int) or not isinstance(n,int) or off<0 or n<0 or off+n>len(combined):
            raise LanguageBlocked('LT68_MATCH_OFFSET_INVALID')
        owners=[idx for idx,row in enumerate(blocks) if row['start']<=off and off+n<=row['end']]
        if len(owners)!=1:raise LanguageBlocked('LT68_FINDING_CROSSES_ARTICLE_BOUNDARY')
        owner=owners[0]
        rule_id=str((match.get('rule') or {}).get('id') or '')
        token=combined[off:off+n]
        before=combined[off-1] if off else ''
        after=combined[off+n] if off+n<len(combined) else ''
        if (rule_id=='GERMAN_SPELLER_RULE' and token in OFFICIAL_SPECIALIST_TERMS
                and not before.isalpha() and not after.isalpha()):
            recognized[owner].append({'term':token,'source':OFFICIAL_SPECIALIST_TERMS[token],
                'offset':off-blocks[owner]['start']})
            continue
        buckets[owner].append({'rule_id':rule_id,
             'message':str(match.get('message') or ''),'offset':off-blocks[owner]['start'],'length':n})
    checks=[]
    for row,issues,allowed in zip(blocks,buckets,recognized):
        checks.append({'article_id':row['article_id'],'article_html_sha256':row['html_sha256'],
            'engine':ENGINE,'jar_sha256':JAR_SHA256,'status':'PASS' if not issues else 'REPAIR_REQUIRED',
            'unresolved_findings':len(issues),'findings':issues,
            'recognized_official_terms':allowed})
    return {'contract':'KMULTI_INDEPENDENT_LT68_BATCH_V1','engine':ENGINE,'jar_sha256':JAR_SHA256,
       'status':'PASS' if all(x['status']=='PASS' for x in checks) else 'REPAIR_REQUIRED',
       'java_process_count':1,'article_count':len(checks),'items':checks}