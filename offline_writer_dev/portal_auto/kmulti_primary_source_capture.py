"""Independent K-Multi shared research owner's ONE source check and capture.

An approved official publisher and retrieved page are NOT a verified fact.
Only this owner decides source eligibility; writing and final output never repeat it.
No old Referenzsystem modules or WordPress calls.
"""
from __future__ import annotations
import hashlib
from html.parser import HTMLParser
from ipaddress import ip_address
import socket
import urllib.request
import urllib.error
import subprocess
import shutil
from urllib.parse import urlsplit
from kmulti_source_owner_policy import approved_source_url, SourceBlocked

MAX_BYTES=3_000_000

class CaptureBlocked(ValueError):pass

class _HTMLText(HTMLParser):
    BLOCKED={'script','style','noscript','svg'}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden=0
        self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag in self.BLOCKED:self.hidden+=1
        elif tag in ('p','h1','h2','h3','li','td','br'):self.parts.append(' ')
    def handle_endtag(self,tag):
        if tag in self.BLOCKED:self.hidden=max(0,self.hidden-1)
        elif tag in ('p','h1','h2','h3','li','td'):self.parts.append(' ')
    def handle_data(self,content):
        if not self.hidden:self.parts.append(content)
    def text(self):return ' '.join(''.join(self.parts).split())

def _public_dns(host):
    try:addresses=socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)
    except (OSError,ValueError) as e:raise CaptureBlocked('SOURCE_DNS_UNAVAILABLE') from e
    if not addresses:raise CaptureBlocked('SOURCE_DNS_UNAVAILABLE')
    for item in addresses:
        try:addr=ip_address(item[4][0])
        except ValueError as e:raise CaptureBlocked('SOURCE_DNS_INVALID_IP') from e
        if not addr.is_global:raise CaptureBlocked('SOURCE_DNS_NOT_PUBLIC')

def _same_official_publisher(original_host, target_host):
    """Accept only the conventional www/non-www alias, never arbitrary subdomains.

    The redirect URL still passes the existing source policy and public-DNS
    checks in the same research owner. This is transport, not a new fact PASS.
    """
    def canonical(host):
        host = (host or '').lower().rstrip('.')
        return host[4:] if host.startswith('www.') else host
    return canonical(original_host) == canonical(target_host)


def _extract_approved_pdf_text(body):
    """Read an independently downloaded PDF from an already approved original publisher.
    
    No OCR and no guessed PASS: missing converter, broken PDF or empty text block.
    Keep the same size, DNS and publisher/redirect restrictions as HTML capture.
    """
    if not body.startswith(b'%PDF-'):
        raise CaptureBlocked('SOURCE_PDF_MAGIC_INVALID')
    pdftotext = shutil.which('pdftotext')
    if not pdftotext:
        # GitHub's ubuntu-latest image does not consistently include poppler.
        # The SAME native research owner uses a pinned pure-Python PDF reader.
        # This is not a second researcher and grants no source/QA PASS.
        try:
            from io import BytesIO
            from pypdf import PdfReader
            reader=PdfReader(BytesIO(body),strict=True)
            if len(reader.pages)>80:
                raise CaptureBlocked('SOURCE_PDF_TOO_MANY_PAGES')
            result=' '.join(' '.join((page.extract_text() or '').split())
                            for page in reader.pages)
        except CaptureBlocked:
            raise
        except (ImportError,ValueError,TypeError,RuntimeError,KeyError,IndexError) as exc:
            raise CaptureBlocked('SOURCE_PDF_EXTRACTION_FAILED') from exc
    else:
        try:
            converted = subprocess.run(
                [pdftotext, '-enc', 'UTF-8', '-nopgbrk', '-', '-'],
                input=body, capture_output=True, timeout=20, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise CaptureBlocked('SOURCE_PDF_EXTRACTION_FAILED') from exc
        if converted.returncode != 0:
            raise CaptureBlocked('SOURCE_PDF_EXTRACTION_FAILED')
        result=' '.join(converted.stdout.decode('utf-8','replace').split())
    if len(result)<60:
        raise CaptureBlocked('SOURCE_TEXT_NOT_SUBSTANTIVE')
    return result

def _render_original_dspiae_article(approved, portal_id, scope):
    """Render the already-approved ORIGINAL publisher page when HTML lacks text.

    The DSPIAE news article is browser-rendered; the initial server HTML has no
    body content. This remains the SAME original source owner: no copied text,
    synthetic source proof, additional QA, or substitute source. Restrict exact
    original publisher and original article path. Fail closed if unavailable.
    """
    import tempfile
    url=approved['url']
    parsed=urlsplit(url)
    if (portal_id!='hobby_depot' or parsed.scheme!='https' or
            parsed.hostname not in ('dspiae.com','www.dspiae.com') or
            parsed.path!='/newsinfo/1073364.html' or parsed.query):
        raise CaptureBlocked('SOURCE_BROWSER_RENDER_NOT_APPROVED_FOR_URL')
    chrome=(shutil.which('google-chrome') or shutil.which('google-chrome-stable')
            or shutil.which('chromium') or shutil.which('chromium-browser'))
    if not chrome:
        raise CaptureBlocked('SOURCE_ORIGINAL_BROWSER_NOT_AVAILABLE')
    # The origin was previously admitted and public DNS validated by the
    # native source verifier. Do NOT load arbitrary supplied URLs.
    with tempfile.TemporaryDirectory(prefix='kmulti-real-original-source-') as profile:
        try:
            proc=subprocess.run([
                chrome,'--headless=new','--no-sandbox','--disable-gpu',
                '--disable-background-networking','--disable-dev-shm-usage',
                '--no-first-run','--no-default-browser-check',
                '--virtual-time-budget=12000','--window-size=1280,900',
                '--user-data-dir='+profile,'--dump-dom',url],
                capture_output=True,timeout=42,check=False)
        except (OSError,subprocess.TimeoutExpired) as exc:
            raise CaptureBlocked('SOURCE_ORIGINAL_BROWSER_RENDER_FAILED') from exc
    if proc.returncode:
        raise CaptureBlocked('SOURCE_ORIGINAL_BROWSER_RENDER_FAILED')
    if len(proc.stdout)>MAX_BYTES:
        raise CaptureBlocked('SOURCE_ORIGINAL_BROWSER_BODY_TOO_LARGE')
    parser=_HTMLText()
    parser.feed(proc.stdout.decode('utf-8','replace'))
    text=parser.text()
    if len(text)<60:
        raise CaptureBlocked('SOURCE_ORIGINAL_BROWSER_TEXT_NOT_SUBSTANTIVE')
    return text

def _retrieve_once(approved,portal_id,scope):
    """Network transport after one research-owner suitability decision."""
    class SamePublisher(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            try:
                new=approved_source_url(newurl,portal_id,factual_claim_scope=scope)
            except SourceBlocked as e:
                raise CaptureBlocked('SOURCE_REDIRECT_NOT_APPROVED') from e
            original=urlsplit(approved['url']).hostname or ''
            target=urlsplit(new['url']).hostname or ''
            # Avoid landing on a new site; later approval of a redirected domain
            # is a separate original source decision, not a hidden redirect.
            if not _same_official_publisher(original,target):
                raise CaptureBlocked('SOURCE_REDIRECT_CHANGED_PUBLISHER')
            _public_dns(target)
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    _public_dns(urlsplit(approved['url']).hostname)
    try:
        request=urllib.request.Request(approved['url'],headers={
            'User-Agent':'KMultiSharedResearch/0.1 (source verification; no publishing)',
            'Accept':'text/html,text/plain', 'Accept-Encoding':'identity'})
        with urllib.request.build_opener(SamePublisher).open(request,timeout=18) as response:
            if response.status!=200:raise CaptureBlocked('SOURCE_HTTP_NOT_OK')
            content_type = response.headers.get_content_type() or ''
            if content_type not in ('text/html','text/plain','application/pdf'):
                raise CaptureBlocked('SOURCE_NOT_HTML_TEXT_OR_PDF')
            body=response.read(MAX_BYTES+1)
            if len(body)>MAX_BYTES:raise CaptureBlocked('SOURCE_BODY_TOO_LARGE')
            if content_type == 'application/pdf':
                if not urlsplit(approved['url']).path.lower().endswith('.pdf'):
                    raise CaptureBlocked('SOURCE_PDF_URL_MISMATCH')
                text=_extract_approved_pdf_text(body)
            else:
                enc=response.headers.get_content_charset() or 'utf-8'
                page=body.decode(enc,'replace')
                parser=_HTMLText();parser.feed(page);text=parser.text()
                if len(text)<60 and urlsplit(approved['url']).hostname in (
                        'dspiae.com','www.dspiae.com'):
                    text=_render_original_dspiae_article(approved,portal_id,scope)
    except CaptureBlocked:raise
    except (OSError,ValueError,UnicodeError) as e:
        # One original source owner: distinguish an unreachable publisher from
        # an invalid quote; never mistake failed network transport for fact QA.
        reason=type(e).__name__
        if isinstance(e,urllib.error.HTTPError):
            reason+='_'+str(e.code)
        elif isinstance(e,urllib.error.URLError) and e.reason is not None:
            reason+='_'+type(e.reason).__name__
        raise CaptureBlocked('SOURCE_REAL_RETRIEVAL_FAILED:'+reason) from e
    if len(text)<60:raise CaptureBlocked('SOURCE_TEXT_NOT_SUBSTANTIVE')
    return text

def capture_one(url,portal_id,*,factual_claim_scope=None,retrieve_original=None):
    """One suitability decision, one independently captured source. NO fact PASS."""
    try:admitted=approved_source_url(url,portal_id,factual_claim_scope=factual_claim_scope)
    except SourceBlocked as e:raise CaptureBlocked(str(e)) from e
    if retrieve_original is None:
        content=_retrieve_once(admitted,portal_id,factual_claim_scope)
    else:
        content=retrieve_original(admitted['url'])
    if not isinstance(content,str) or len(content)<60:raise CaptureBlocked('SOURCE_TEXT_NOT_SUBSTANTIVE')
    return {'contract':'KMULTI_ONE_SOURCE_CAPTURE_V1',
       'status':'SOURCE_RETRIEVED_NOT_FACT_CHECKED',
       'owner':'SHARED_RESEARCH_OWNER',
       'portal_id':portal_id,'url':admitted['url'],
       'source_kind':admitted['source_kind'],
       'content_sha256':hashlib.sha256(content.encode('utf-8')).hexdigest(),
       'text_characters':len(content),'article_authoring_approved':False,
       'publish_allowed':False}

def verify_excerpts_once(url,portal_id,claims,*,factual_claim_scope=None,retrieve_original=None):
    """One original-source admission and retrieval for N excerpts, no second QA.

    Exact occurrence of a quotation proves provenance ONLY. Whether the quote
    entails the stated article claim is an editorial research-owner decision,
    never auto-claimed by this simple transport/evidence matcher.
    """
    if not isinstance(claims,list) or not claims:
        raise CaptureBlocked('CLAIM_EXCERPTS_MISSING')
    try:
        admitted=approved_source_url(url,portal_id,factual_claim_scope=factual_claim_scope)
    except SourceBlocked as e:
        raise CaptureBlocked(str(e)) from e
    content=(_retrieve_once(admitted,portal_id,factual_claim_scope) if retrieve_original is None
             else retrieve_original(admitted['url']))
    if not isinstance(content,str) or len(content)<60:
        raise CaptureBlocked('SOURCE_TEXT_NOT_SUBSTANTIVE')
    normalized=' '.join(content.split()).casefold()
    excerpts=[]
    for i,claim in enumerate(claims):
        if not isinstance(claim,dict) or set(claim)!={'statement','evidence_text'}:
            raise CaptureBlocked('CLAIM_EXCERPT_SCHEMA_INVALID')
        statement,quote=claim['statement'],claim['evidence_text']
        if not isinstance(statement,str) or not isinstance(quote,str) or not quote.strip() or not statement.strip():
            raise CaptureBlocked('CLAIM_EXCERPT_EMPTY')
        if ' '.join(statement.split()).casefold()==' '.join(quote.split()).casefold():
            raise CaptureBlocked('CLAIM_MUST_NOT_REPEAT_QUOTE_AS_PROOF')
        if ' '.join(quote.split()).casefold() not in normalized:
            raise CaptureBlocked('EXCERPT_NOT_IN_RETRIEVED_ORIGINAL:'+str(i))
        excerpts.append({'position':i,'statement':statement,'evidence_text':quote,
             'evidence_sha256':hashlib.sha256(quote.encode('utf-8')).hexdigest()})
    return {'contract':'KMULTI_REAL_ORIGINAL_SOURCE_EXCERPTS_V1',
        'status':'EXCERPTS_MATCHED_SEMANTIC_RESEARCH_APPROVAL_OPEN',
        'owner':'SHARED_RESEARCH_OWNER','portal_id':portal_id,
        'source_url':admitted['url'],'source_kind':admitted['source_kind'],
        'retrieved_original_sha256':hashlib.sha256(content.encode('utf-8')).hexdigest(),
        'excerpt_count':len(excerpts),'excerpts':excerpts,
        'research_complete':False,'writer_allowed':False,'publish_allowed':False}