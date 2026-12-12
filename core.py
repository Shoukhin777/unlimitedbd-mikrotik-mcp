# Created and owned by Shoukhin.
"""Bounded GET-only client for one operator-selected origin."""
import json,http.client,ssl,time
from urllib.parse import urlsplit
from pathlib import Path
MAX_RESPONSE=2*1024*1024
def parse_origin(url,require_tls=False):
    if not isinstance(url,str) or not 1<=len(url)<=2048 or any(ord(c)<=32 or ord(c)==127 for c in url):raise ValueError("invalid origin")
    p=urlsplit(url)
    if p.scheme not in ("https","http") or not p.hostname or p.username is not None or p.password is not None or p.path not in ("","/") or p.query or p.fragment:raise ValueError("root origin required")
    if p.scheme!="https" and (require_tls or p.hostname not in ("127.0.0.1","::1")):raise ValueError("TLS required for non-loopback or protected origin")
    return p.scheme,p.hostname,p.port or (443 if p.scheme=="https" else 80)
def reject(_):raise ValueError("nonfinite JSON value")
def decode(raw):
    if len(raw)>MAX_RESPONSE:raise ValueError("response exceeds byte limit")
    return json.loads(raw.decode("utf-8"),parse_constant=reject)
class HttpSource:
    def __init__(self,origin,allowed,authorization=None,require_tls=False):
        self.scheme,self.host,self.port=parse_origin(origin,require_tls)
        self.allowed=frozenset(allowed)
        if authorization is not None and (not isinstance(authorization,str) or len(authorization)>8192 or not authorization.isascii() or any(ord(c)<32 or ord(c)==127 for c in authorization)):raise ValueError("invalid authorization value")
        self.authorization=authorization
    def get(self,path):
        if path not in self.allowed:raise ValueError("endpoint not allowlisted")
        if self.scheme=="https":conn=http.client.HTTPSConnection(self.host,self.port,timeout=5,context=ssl.create_default_context())
        else:conn=http.client.HTTPConnection(self.host,self.port,timeout=5)
        headers={"Accept":"application/json","Accept-Encoding":"identity","Connection":"close"}
        if self.authorization:headers["Authorization"]=self.authorization
        deadline=time.monotonic()+15
        try:
            conn.request("GET",path,headers=headers)
            response=conn.getresponse()
            if response.status!=200:raise ValueError("endpoint rejected request")
            if response.getheader("Content-Encoding","identity").lower()!="identity":raise ValueError("encoded body refused")
            n=response.getheader("Content-Length")
            if n is not None and (not n.isdecimal() or len(n)>10 or int(n)>MAX_RESPONSE):raise ValueError("invalid response length")
            parts=[];size=0
            while True:
                if time.monotonic()>deadline:raise TimeoutError("response deadline")
                b=response.read1(min(65536,MAX_RESPONSE+1-size))
                if not b:break
                parts.append(b);size+=len(b)
                if size>MAX_RESPONSE:raise ValueError("response exceeds byte limit")
            if n is not None and size!=int(n):raise ValueError("incomplete response")
            return decode(b"".join(parts))
        except (OSError,ValueError,http.client.HTTPException,UnicodeError,RecursionError):raise ValueError("approved endpoint query failed") from None
        finally:conn.close()
class FixtureSource:
    def __init__(self,path,allowed):
        with Path(path).open("rb") as f:d=decode(f.read(MAX_RESPONSE+1))
        if not isinstance(d,dict) or set(d)!=set(allowed):raise ValueError("fixture endpoints must match allowlist")
        self.data=d
    def get(self,path):
        if path not in self.data:raise ValueError("endpoint not allowlisted")
        return self.data[path]
def label(v,maxlen=256):
    if not isinstance(v,str) or not v.strip() or len(v)>maxlen:raise ValueError("invalid text field")
    return v
def uint(v):
    if type(v) is int and 0<=v<=2**64-1:return v
    if isinstance(v,str) and v.isascii() and v.isdecimal() and len(v)<=20 and int(v)<=2**64-1:return int(v)
    raise ValueError("invalid counter")
def records(v,limit=10000):
    if not isinstance(v,list) or len(v)>limit or any(not isinstance(x,dict) for x in v):raise ValueError("invalid response inventory")
    return v

PATHS=["/rest/system/resource","/rest/interface"]
def flag(v):
    if v in ("true","false") and isinstance(v,str):return v=="true"
    if type(v) is bool:return v
    raise ValueError("invalid boolean field")
def resources(src):
    d=src.get(PATHS[0])
    if not isinstance(d,dict):raise ValueError("invalid resource response")
    cpu=uint(d.get("cpu-load"));total=uint(d.get("total-memory"));free=uint(d.get("free-memory"))
    if cpu>100 or free>total:raise ValueError("inconsistent resource values")
    return {"version":label(d.get("version")),"cpu_load_percent":cpu,"total_memory_bytes":total,"free_memory_bytes":free}
def interfaces(src):
    items=records(src.get(PATHS[1]));running=disabled=0
    for x in items:
        running+=flag(x.get("running"));disabled+=flag(x.get("disabled"))
    return {"interface_count":len(items),"running_count":running,"disabled_count":disabled}
