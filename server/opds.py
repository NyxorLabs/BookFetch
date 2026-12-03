"""Read-only OPDS 1/2 catalog adapter for operator-configured authorized sources."""
import json
import base64
import hashlib
import hmac
import secrets
import os
import re
import sqlite3
import logging
import time
import socket
import ssl
import http.client
from server import opds_art, opds_net, opds_cache
from contextlib import closing
from urllib.parse import urlsplit, urljoin, quote
from defusedxml import ElementTree
from server import config as app_config
from server import engine

MAX_FEED = 2 * 1024 * 1024
MAX_ITEMS = 100
LOG = logging.getLogger(__name__)
_NAV_KEY = secrets.token_bytes(32)
ATOM = "{http://www.w3.org/2005/Atom}"
TYPES = {"application/epub+zip": "epub", "application/vnd.comicbook+zip": "cbz", "application/x-cbz": "cbz"}


def catalog_url(value):
    try:
        u = urlsplit(value)
        if (len(value)>4096 or u.scheme!="https" or not u.hostname or u.username or u.password
                or u.fragment or u.port not in (None,443) or not value.isascii()
                or any(ord(c)<=32 or ord(c)==127 for c in value) or chr(92) in value):
            raise ValueError()
        return u
    except ValueError:
        raise engine.ProviderError("invalid_catalog_url") from None


def catalogs(raw=None):
    try:
        if raw is None:
            raw = json.loads(app_config.getenv("BOOKFETCH_OPDS_CATALOGS", "[]"))
        if not isinstance(raw,list) or len(raw)>20:
            raise ValueError()
        result = {}
        for item in raw:
            key, name, root = item["id"], item["name"], item["url"]
            template = item.get("search_template", "")
            if not all(isinstance(v,str) for v in (key,name,root,template)) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,40}",key) or key in result or not 1<=len(name)<=100:
                raise ValueError()
            host = catalog_url(root).hostname
            if template:
                if template.count("{searchTerms}")!=1 or catalog_url(template.replace("{searchTerms}","test")).hostname!=host:
                    raise ValueError()
            max_attempts=item.get("max_attempts",opds_net.DEFAULT_ATTEMPTS)
            if type(max_attempts) is not int or not 1<=max_attempts<=opds_net.MAX_ATTEMPTS:
                raise ValueError()
            attempt_timeout=item.get("attempt_timeout",opds_net.BUDGET)
            if type(attempt_timeout) is not int or not 1<=attempt_timeout<=opds_net.MAX_ATTEMPT_TIMEOUT:
                raise ValueError()
            config={"id":key,"name":name,"url":root,"search_template":template,"max_attempts":max_attempts,"attempt_timeout":attempt_timeout}
            mode=item.get("auth_type","none")
            if mode not in ("none","basic","bearer","api_key"):
                raise ValueError()
            if mode!="none":
                user=item.get("auth_user","") if mode=="basic" else ""
                secret=item.get("auth_secret","")
                if not isinstance(user,str) or not isinstance(secret,str) or not 1<=len(secret)<=2048:
                    raise ValueError()
                if mode=="basic":
                    if not 1<=len(user)<=256 or ":" in user or any(ord(c)<32 or ord(c)==127 for c in user+secret):
                        raise ValueError()
                elif not re.fullmatch(r"[!-~]{1,2048}",secret):
                    raise ValueError()
                config.update(auth_type=mode,auth_user=user,auth_secret=secret)
            result[key]=config
        return result
    except (ValueError,TypeError,KeyError,engine.ProviderError):
        raise engine.ProviderError("invalid_catalog_configuration") from None


def seed_catalogs(db):
    if db.execute("SELECT 1 FROM metadata WHERE key='opds_catalogs'").fetchone():
        return
    try:
        initial = list(catalogs().values())
    except engine.ProviderError:
        # Invalid bootstrap configuration is recoverable through settings.
        initial = []
    db.execute("INSERT INTO metadata VALUES (?,?)", ("opds_catalogs", json.dumps(initial, ensure_ascii=False)))


def saved_catalogs(path):
    with closing(sqlite3.connect(path, timeout=5)) as db:
        row = db.execute("SELECT value FROM metadata WHERE key='opds_catalogs'").fetchone()
    return catalogs(json.loads(row[0])) if row else catalogs()


def public_catalog(catalog):
    result={k:v for k,v in catalog.items() if k!="auth_secret"}
    if catalog.get("auth_type","none")!="none":
        result["auth_configured"]=bool(catalog.get("auth_secret"))
    return result


def authenticated(catalog):
    return catalog.get("auth_type","none")!="none"


def auth_headers(catalog,url):
    if not authenticated(catalog):
        return {}
    if catalog_url(url).hostname!=catalog_url(catalog["url"]).hostname:
        raise engine.ProviderError("catalog_auth_origin")
    mode=catalog["auth_type"]
    secret=catalog["auth_secret"]
    if mode=="basic":
        value=base64.b64encode((catalog["auth_user"]+":"+secret).encode("utf-8")).decode("ascii")
        return {"Authorization":"Basic "+value}
    if mode=="bearer":
        return {"Authorization":"Bearer "+secret}
    return {"X-API-Key":secret}


def save_catalogs(path, raw):
    with closing(sqlite3.connect(path, timeout=5)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        row=db.execute("SELECT value FROM metadata WHERE key='opds_catalogs'").fetchone()
        old=catalogs(json.loads(row[0])) if row else {}
        merged=[]
        for item in raw:
            item=dict(item)
            previous=old.get(item.get("id"),{})
            if item.get("max_attempts") is None:
                item["max_attempts"]=previous.get("max_attempts",opds_net.DEFAULT_ATTEMPTS)
            if item.get("attempt_timeout") is None:
                item["attempt_timeout"]=previous.get("attempt_timeout",opds_net.BUDGET)
            mode=item.get("auth_type","none")
            if mode!="none" and not item.get("auth_secret"):
                if (previous.get("auth_type")!=mode or
                    previous.get("auth_user","")!=(item.get("auth_user","") if mode=="basic" else "") or
                    catalog_url(previous.get("url","")).hostname!=catalog_url(item["url"]).hostname):
                    raise engine.ProviderError("invalid_catalog_configuration")
                item["auth_secret"]=previous.get("auth_secret","")
            merged.append(item)
        validated=list(catalogs(merged).values())
        db.execute("INSERT OR REPLACE INTO metadata VALUES (?,?)", ("opds_catalogs", json.dumps(validated,ensure_ascii=False)))
    return [public_catalog(c) for c in validated]


def fetch_feed(url,headers=None):
    return opds_net.fetch(url,headers,fetch_feed_once)


def fetch_feed_once(url,auth=None):
    return opds_net.once(url,auth)


def plain(value, limit=300):
    return value.strip()[:limit] if isinstance(value,str) else ""


def acquisition(rel, media, href, base):
    if isinstance(rel,str):
        rel=rel.split()
    if not isinstance(rel,list) or not any(x in ("http://opds-spec.org/acquisition","http://opds-spec.org/acquisition/open-access") for x in rel):
        return None
    if not isinstance(media,str) or not isinstance(href,str):
        return None
    fmt=TYPES.get(media.split(";")[0].strip().lower())
    if not fmt:
        return None
    try:
        url=urljoin(base,href)
        engine.check_reference(url)
        if len(url)>2048:
            return None
        return {"format":fmt,"url":url}
    except (ValueError,engine.ProviderError):
        return None


def navigation(rel, media, href, base, title=None):
    if isinstance(rel,str):
        rel=rel.split()
    if not isinstance(rel,list) or not isinstance(media,str) or not isinstance(href,str):
        return None
    kind=media.split(";")[0].strip().lower()
    if kind not in ("application/atom+xml","application/opds+json"):
        return None
    if any(isinstance(x,str) and x.startswith("http://opds-spec.org/acquisition") for x in rel):
        return None
    try:
        url=urljoin(base,href)
        if catalog_url(url).hostname!=catalog_url(base).hostname:
            return None
        result = {"url":url,"rel":"next" if "next" in rel else "previous" if "previous" in rel or "prev" in rel else "section"}
        if any(isinstance(x,str) and (x=="author" or x.endswith("/author")) for x in rel):
            result["kind"]="author"
        elif any(isinstance(x,str) and (x=="series" or x.endswith("/series")) for x in rel):
            result["kind"]="series"
        if plain(title):
            result["label"] = plain(title, 100)
        elif any(isinstance(x,str) and (x=="author" or x.endswith("/author")) for x in rel):
            result["label"] = "Автор"
        elif any(isinstance(x,str) and (x=="series" or x.endswith("/series")) for x in rel):
            result["label"] = "Серия"
        return result
    except (ValueError,engine.ProviderError):
        return None


def cover_advertised(links):
    for link in links:
        if not isinstance(link,dict):
            continue
        rel=link.get("rel",[])
        rel=rel.split() if isinstance(rel,str) else rel
        if isinstance(rel,list) and any(x in ("http://opds-spec.org/image/thumbnail","http://opds-spec.org/thumbnail","thumbnail",
                                               "http://opds-spec.org/image","http://opds-spec.org/cover","cover") for x in rel):
            return True
    return False


def cover_reference(links, base):
    """Prefer a same-origin thumbnail; never follow arbitrary image hosts."""
    candidates=[]
    for link in links:
        if not isinstance(link,dict):
            continue
        rel=link.get("rel",[])
        rel=rel.split() if isinstance(rel,str) else rel
        if not isinstance(rel,list):
            continue
        thumb=any(x in ("http://opds-spec.org/image/thumbnail","http://opds-spec.org/thumbnail","thumbnail") for x in rel)
        full=any(x in ("http://opds-spec.org/image","http://opds-spec.org/cover","cover") for x in rel)
        if not thumb and not full:
            continue
        media=link.get("type","")
        if media and (not isinstance(media,str) or media.split(";")[0].lower() not in ("image/jpeg","image/png","image/webp","image/gif")):
            continue
        href=link.get("href")
        if not isinstance(href,str):
            continue
        try:
            url=urljoin(base,href)
            if catalog_url(url).hostname==catalog_url(base).hostname:
                candidates.append((0 if thumb else 1,url))
        except (ValueError,engine.ProviderError):
            continue
    return min(candidates,key=lambda x:x[0])[1] if candidates else None


def publication_navigation(metadata, base):
    result=[]
    belongs=metadata.get("belongsTo",{})
    for kind,values in (("author",metadata.get("author",[])),
                        ("series",belongs.get("series",[]) if isinstance(belongs,dict) else [])):
        if isinstance(values,(str,dict)):
            values=[values]
        if not isinstance(values,list):
            continue
        for value in values[:20]:
            if not isinstance(value,dict) or not isinstance(value.get("links"),list):
                continue
            for link in value["links"][:20]:
                if not isinstance(link,dict):
                    continue
                n=navigation(link.get("rel",[]),link.get("type",""),link.get("href"),base,value.get("name"))
                if n:
                    n["kind"]=kind
                    result.append(n)
    return result


def pagination_number(value, minimum=0):
    # Bound untrusted metadata and keep it exactly representable in JavaScript.
    if isinstance(value,str):
        if not re.fullmatch(r"[0-9]{1,15}",value.strip()):
            return None
        value=int(value)
    return value if type(value) is int and minimum<=value<=10**12 else None


def pagination_metadata(total=None, per_page=None, current=None, start=None):
    total=pagination_number(total)
    per_page=pagination_number(per_page,1)
    current=pagination_number(current,1)
    start=pagination_number(start)
    pages=(total+per_page-1)//per_page if total is not None and per_page is not None else None
    if current is not None and pages is not None and current>max(1,pages):
        pages=None
    return {"total_items":total,"items_per_page":per_page,"current_page":current,
            "start_index":start,"total_pages":pages}


def atom_pagination(root):
    values={}
    for namespace in ("http://a9.com/-/spec/opensearch/1.1/","http://a9.com/-/spec/opensearch/1.0/"):
        for name in ("totalResults","itemsPerPage","startIndex"):
            value=root.findtext("{"+namespace+"}"+name)
            if value is not None and name not in values:
                values[name]=value
    # startIndex may be zero-based or one-based. Preserve it without guessing page number.
    return pagination_metadata(values.get("totalResults"),values.get("itemsPerPage"),start=values.get("startIndex"))


def publication_key(item, identifier=None):
    # Prefer the source's stable ID. Otherwise use actual acquisition targets or
    # exact navigation-section targets; never merge books merely by title/author.
    if isinstance(identifier,str) and identifier.strip():
        identity=["id",identifier.strip()]
    elif item["files"]:
        identity=["files",sorted((v["format"],v["url"]) for v in item["files"])]
    elif not item["authors"] and item["navigation"] and not item.get("cover_status") and not item.get("cover_reference"):
        targets=sorted(n["url"] for n in item["navigation"] if not n.get("kind"))
        if not targets:
            return None
        identity=["section",targets]
    else:
        return None
    return hashlib.sha256(json.dumps(identity,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()


def parse_feed(data, base):
    try:
        if data.lstrip().startswith((b"{",b"[")):
            root=json.loads(data)
            if not isinstance(root,dict):
                raise ValueError()
            pubs=root.get("publications",[])
            nav=root.get("navigation",[])
            if not isinstance(pubs,list) or not isinstance(nav,list):
                raise ValueError()
            items=[]
            for p in pubs[:MAX_ITEMS]:
                m=p.get("metadata",{})
                authors=m.get("author",[])
                if isinstance(authors,(str,dict)):
                    authors=[authors]
                names=[plain(a.get("name") if isinstance(a,dict) else a) for a in authors]
                links=[acquisition(l.get("rel"),l.get("type"),l.get("href"),base) for l in p.get("links",[])]
                item={"title":plain(m.get("title")) or "Без названия","authors":", ".join(filter(None,names))[:500],"description":plain(m.get("description"),1000),"files":[l for l in links if l],"navigation":publication_navigation(m,base)}
                images=p.get("images",[])
                if isinstance(images,list):
                    # OPDS 2 images need not carry rel; their order is significant.
                    image=cover_reference([{**x,"rel":x.get("rel") or "cover"} for x in images if isinstance(x,dict)],base)
                    if image:
                        item["cover_reference"]=image
                    elif images:
                        item["cover_status"]="unsupported"
                if "cover_reference" not in item:
                    item.setdefault("cover_status","missing")
                item["item_key"]=publication_key(item,m.get("identifier"))
                items.append(item)
            for l in nav[:max(0,MAX_ITEMS-len(items))]:
                n=navigation(l.get("rel",[]),l.get("type","application/opds+json"),l.get("href"),base)
                if n:
                    item={"title":plain(l.get("title")) or "Раздел","authors":"","description":"","files":[],"navigation":[n]}
                    item["item_key"]=publication_key(item)
                    items.append(item)
            pages=[navigation(l.get("rel"),l.get("type","application/opds+json"),l.get("href"),base) for l in root.get("links",[])]
            meta=root.get("metadata")
            meta=meta if isinstance(meta,dict) else {}
            return {"protocol":"OPDS 2.0","items":items,"pages":[n for n in pages if n and n["rel"]!="section"],"truncated":len(pubs)+len(nav)>MAX_ITEMS,
                    "pagination":pagination_metadata(meta.get("numberOfItems"),meta.get("itemsPerPage"),meta.get("currentPage"))}
        root=ElementTree.fromstring(data)
        if root.tag!=ATOM+"feed":
            raise ValueError()
        entries=root.findall(ATOM+"entry")
        items=[]
        for e in entries[:MAX_ITEMS]:
            links=[acquisition(l.get("rel"),l.get("type"),l.get("href"),base) for l in e.findall(ATOM+"link")]
            nav=[navigation(l.get("rel",""),l.get("type",""),l.get("href"),base,l.get("title")) for l in e.findall(ATOM+"link")]
            names=[plain(a.findtext(ATOM+"name")) for a in e.findall(ATOM+"author")]
            item={"title":plain(e.findtext(ATOM+"title")) or "Без названия","authors":", ".join(filter(None,names))[:500],"description":plain(e.findtext(ATOM+"summary"),1000),"files":[l for l in links if l],"navigation":[n for n in nav if n]}
            image_links=[l.attrib for l in e.findall(ATOM+"link")]
            image=cover_reference(image_links,base)
            if image:
                item["cover_reference"]=image
            elif cover_advertised(image_links):
                item["cover_status"]="unsupported"
            elif item["files"] or item["authors"]:
                item["cover_status"]="missing"
            item["item_key"]=publication_key(item,e.findtext(ATOM+"id"))
            items.append(item)
        pages=[navigation(l.get("rel",""),l.get("type","application/atom+xml"),l.get("href"),base) for l in root.findall(ATOM+"link")]
        return {"protocol":"OPDS 1.x","items":items,"pages":[n for n in pages if n and n["rel"]!="section"],"truncated":len(entries)>MAX_ITEMS,"pagination":atom_pagination(root)}
    except Exception:
        raise engine.ProviderError("invalid_catalog_feed") from None


def make_token(catalog_id, url):
    payload=json.dumps([catalog_id,url],separators=(",",":")).encode()
    sig=hmac.new(_NAV_KEY,payload,hashlib.sha256).digest()
    return base64.urlsafe_b64encode(sig+payload).decode()


def read_token(catalog, token):
    try:
        raw=base64.b64decode(token,altchars=b"-_",validate=True)
        sig,payload=raw[:32],raw[32:]
        if not hmac.compare_digest(sig,hmac.new(_NAV_KEY,payload,hashlib.sha256).digest()):
            raise ValueError()
        key,url=json.loads(payload)
        if key!=catalog["id"] or catalog_url(url).hostname!=catalog_url(catalog["url"]).hostname:
            raise ValueError()
        return url
    except (ValueError,TypeError,engine.ProviderError):
        raise engine.ProviderError("invalid_navigation_token") from None


def search_target(href,base,query):
    """Expand only the supported search variable and optional OPDS variables."""
    if not isinstance(href,str) or len(href)>4096:
        return None
    if href.count("{searchTerms}")+href.count("{searchTerms?}")!=1:
        return None
    href=href.replace("{searchTerms}",quote(query,safe="")).replace("{searchTerms?}",quote(query,safe=""))
    href=re.sub(r"\{(?:count|startIndex|startPage|language|inputEncoding|outputEncoding)\?\}","",href)
    if "{" in href or "}" in href:
        return None
    try:
        url=urljoin(base,href)
        if catalog_url(url).hostname==catalog_url(base).hostname:
            return url
    except (ValueError,engine.ProviderError):
        pass
    return None


def search_links(data):
    try:
        if data.lstrip().startswith(b"{"):
            root=json.loads(data)
            links=root.get("links",[])
            return [(l.get("href"),l.get("type","")) for l in links if isinstance(l,dict)
                    and ("search" in (l["rel"].split() if isinstance(l.get("rel"),str) else l.get("rel") or []))]
        root=ElementTree.fromstring(data)
        if root.tag!=ATOM+"feed":
            raise ValueError()
        return [(l.get("href"),l.get("type","")) for l in root.findall(ATOM+"link")
                if "search" in l.get("rel","").split()]
    except Exception:
        raise engine.ProviderError("invalid_catalog_feed") from None


def discover_search(catalog,query,fetcher):
    base=catalog["url"]
    links=search_links(fetcher(base))
    supported=("application/atom+xml","application/opds+json","application/json")
    descriptions=[]
    for href,media in links[:20]:
        kind=media.split(";")[0].strip().lower() if isinstance(media,str) else ""
        if kind in supported or not kind:
            target=search_target(href,base,query)
            if target:
                return target
        if kind=="application/opensearchdescription+xml" and isinstance(href,str):
            try:
                url=urljoin(base,href)
                if catalog_url(url).hostname==catalog_url(base).hostname and "{" not in url and "}" not in url:
                    descriptions.append(url)
            except (ValueError,engine.ProviderError):
                continue
    for url in dict.fromkeys(descriptions[:3]):
        try:
            root=ElementTree.fromstring(fetcher(url))
            if root.tag not in ("{http://a9.com/-/spec/opensearch/1.1/}OpenSearchDescription",
                                "{http://a9.com/-/spec/opensearch/1.0/}OpenSearchDescription"):
                continue
            namespace=root.tag.split("}")[0]+"}"
            for item in root.findall(namespace+"Url")[:20]:
                if item.get("type","").split(";")[0].strip().lower() not in supported:
                    continue
                target=search_target(item.get("template"),url,query)
                if target:
                    return target
        except (ElementTree.ParseError,ValueError):
            continue
    raise engine.ProviderError("catalog_search_not_configured")


def browse(catalog, query, fetcher=fetch_feed, token=None):
    if authenticated(catalog):
        original_fetcher=fetcher
        def fetcher(url):
            return original_fetcher(url,auth_headers(catalog,url))
    def cached_fetch(url,purpose):
        with opds_cache.scope(catalog,purpose):
            return fetcher(url)
    url=catalog["url"]
    if token:
        if query:
            raise engine.ProviderError("invalid_navigation_token")
        url=read_token(catalog,token)
    elif query:
        if catalog["search_template"]:
            url=catalog["search_template"].replace("{searchTerms}",quote(query,safe=""))
        else:
            url=discover_search(catalog,query,lambda u:cached_fetch(u,"discovery_root" if u==catalog["url"] else "discovery"))
    # Root and navigation results remain live; only discovery parameters are retained.
    result=parse_feed(cached_fetch(url,"search" if query or token else "root"),url)
    result["refresh_token"]=make_token(catalog["id"],url)
    if authenticated(catalog):
        # Credentials and authenticated acquisition remain on the configured origin.
        for item in result["items"]:
            item["files"]=[f for f in item["files"] if catalog_url(f["url"]).hostname==catalog_url(catalog["url"]).hostname]
            for f in item["files"]:
                f["catalog_id"]=catalog["id"]
    for item in result["items"]:
        url=item.pop("cover_reference",None)
        if url:
            item["cover_token"]=opds_art.issue(catalog,url)
            item["cover_status"]="available"
    for n in result["pages"]+[n for item in result["items"] for n in item["navigation"]]:
        n["token"]=make_token(catalog["id"],n.pop("url"))
    return result


def check_connection(catalog):
    def fetch(url):
        return fetch_feed(url,auth_headers(catalog,url))
    raw=fetch(catalog["url"])
    result=parse_feed(raw,catalog["url"])
    search="manual" if catalog["search_template"] else "unavailable"
    if search!="manual":
        try:
            discover_search(catalog,"test",lambda url:raw if url==catalog["url"] else fetch(url))
            search="auto"
        except engine.ProviderError as exc:
            if str(exc)!="catalog_search_not_configured":
                raise
    return {"protocol":result["protocol"],"items":len(result["items"]),
            "search_mode":search,"authenticated":authenticated(catalog)}
