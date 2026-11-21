"""One K-Multi factual review audit for all 30 existing Hobby paragraphs.
One source owner, one retrieval per source URL, no K0 writer, no final QA PASS.
"""
from __future__ import annotations
import json
from pathlib import Path
import re
import sys
from html import unescape
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'portal_auto'))
from kmulti_primary_source_capture import verify_excerpts_once,capture_one
def text_paragraphs(html):
    return [unescape(re.sub(r'<[^>]*>','',p)).strip() for p in re.findall(r'<p>(.*?)</p>',html,re.S)]
def audit(draft,review,*,retrieve_original=None):
    if review.get('contract')!='KMULTI_HOBBY_THIRTY_PARAGRAPH_FACT_REVIEW_V1':
        raise ValueError('REVIEW_CONTRACT_INVALID')
    if draft.get('contract')!='KMULTI_HOBBY_AUTHOR_DRAFT_V1' or len(draft.get('articles',[]))!=3:
        raise ValueError('THREE_ORIGINAL_DRAFT_ARTICLES_REQUIRED')
    if len(review.get('articles',[]))!=3:
        raise ValueError('THREE_ARTICLE_REVIEWS_REQUIRED')
    batch_sources=set()
    quoted=defaultdict(list)
    reviewed=0
    bykind=defaultdict(int)
    for article,entry in zip(draft['articles'],review['articles']):
        if entry['article_id']!=article['article_id'] or entry['title']!=article['original_five_fields']['title']:
            raise ValueError('WRONG_ARTICLE_REVIEW_IDENTITY')
        paragraphs=text_paragraphs(article['html'])
        rows=entry['paragraphs']
        if len(paragraphs)!=10 or len(rows)!=10:
            raise ValueError('ALL_10_PARAGRAPHS_MUST_BE_REVIEWED')
        for j,(p,r) in enumerate(zip(paragraphs,rows),1):
            if r['paragraph_number']!=j or not r['article_quote'] or r['article_quote'] not in p:
                raise ValueError('REVIEW_PARAGRAPH_TEXT_IDENTITY_MISMATCH:'+str(j))
            k=r['kind']
            if k not in ('SOURCE_CONTEXT_REVIEWED','PRACTICAL_GUIDANCE_NOT_EMPIRICAL_STATISTIC','CONCLUSION_RESTATING_REVIEWED_POINTS'):
                raise ValueError('REVIEW_KIND_UNAPPROVED')
            if not r['review_note']:
                raise ValueError('REVIEW_EXPLANATION_MISSING')
            if k=='SOURCE_CONTEXT_REVIEWED':
                url,excerpt=r['source_url'],r['source_excerpt']
                if url not in article['sources']:
                    raise ValueError('SOURCE_NOT_IN_ARTICLE_REFERENCE_LIST')
                if not isinstance(excerpt,str) or len(excerpt)<12:
                    raise ValueError('NO_REAL_EXCERPT')
                # One shared source owner checks ALL excerpts for a URL in one retrieval.
                quoted[url].append({'statement':r['article_quote'],'evidence_text':excerpt})
            elif r.get('source_url') or r.get('source_excerpt'):
                raise ValueError('NONFACT_ROW_HAS_UNOWNED_SOURCE_DECISION')
            reviewed+=1
            bykind[k]+=1
        batch_sources.update(article['sources'])
    if reviewed!=30 or not quoted:
        raise ValueError('INCOMPLETE_PARAGRAPH_AUDIT')
    captured=[]
    for url in sorted(batch_sources):
        host=__import__('urllib.parse',fromlist=['urlsplit']).urlsplit(url).hostname or ''
        scope='OWN_FACILITY' if any(host.endswith(d) for d in
              ('bsc-heidelberg.de','tsv-jahn-freising.de','bsc-karlsruhe.de','bsv-erlangen.de')) else None
        kwargs={'factual_claim_scope':scope}
        if retrieve_original is not None:kwargs['retrieve_original']=retrieve_original
        if url in quoted:
            receipt=verify_excerpts_once(url,'hobby_depot',quoted[url],**kwargs)
            if receipt['excerpt_count']!=len(quoted[url]) or receipt['research_complete'] is not False:
                raise ValueError('SOURCE_EXCERPT_OWNER_PROOF_INVALID')
            captured.append({'url':url,'excerpt_count':receipt['excerpt_count'],
                'source_sha256':receipt['retrieved_original_sha256'],'status':receipt['status']})
        else:
            receipt=capture_one(url,'hobby_depot',**kwargs)
            captured.append({'url':url,'excerpt_count':0,
                'source_sha256':receipt['content_sha256'],'status':receipt['status']})
    return {'contract':'KMULTI_HOBBY_SOURCE_EVIDENCE_PARAGRAPH_AUDIT_V1',
        'status':'THIRTY_PARAGRAPHS_REVIEWED_ORIGINAL_QUOTES_MATCHED_NO_FINAL_RESEARCH_SIGNOFF',
        'articles':3,'paragraphs_reviewed':reviewed,'paragraph_kinds':dict(bykind),
        'distinct_original_sources_checked_once':len(captured),
        'real_source_excerpt_count':sum(len(x) for x in quoted.values()),
        'sources':captured,'research_complete':False,'writer_allowed':False,
        'publish_allowed':False,'old_k0_called':False}
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    draft=json.loads((root/'fixtures/kmulti_hobby_3_authored_faq.json').read_text(encoding='utf-8'))
    review=json.loads((root/'HOBBY_3_FACT_REVIEW_20261121.json').read_text(encoding='utf-8'))
    result=audit(draft,review)
    (root/'KMULTI_HOBBY_FACT_AUDIT_RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
