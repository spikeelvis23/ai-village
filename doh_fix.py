import ipaddress, json, socket, time, urllib.parse, urllib.request
_O, _C, _B = socket.getaddrinfo, {}, 9999999999.0
def _ip(h):
    try: ipaddress.ip_address(h); return True
    except Exception: return False
def _doh(h):
    now, hit = time.time(), _C.get(h)
    if hit and now < hit[1]: return hit[0]
    u = f"https://1.1.1.1/dns-query?name={urllib.parse.quote(h)}&type=A"
    with urllib.request.urlopen(urllib.request.Request(u, headers={"Accept":"application/dns-json"}), timeout=5) as r:
        ips = [a["data"] for a in (json.loads(r.read()).get("Answer") or []) if a.get("type")==1 and _ip(a.get("data",""))]
    if ips: _C[h] = (ips, now + 300)
    return ips
def _g(h, p, f=0, t=0, pr=0, fl=0):
    global _B
    if not h or h in ("localhost","ip6-localhost") or _ip(str(h)) or f==socket.AF_INET6: return _O(h,p,f,t,pr,fl)
    pn = int(p) if isinstance(p,int) or (isinstance(p,str) and p.isdigit()) else {"http":80,"https":443}.get(str(p),0)
    if time.time() >= _B:
        try: return _O(h,p,f,t,pr,fl)
        except socket.gaierror: _B = time.time() + 120
    ips = _doh(str(h))
    return [(socket.AF_INET, t or socket.SOCK_STREAM, pr or socket.IPPROTO_TCP, "", (ip, pn)) for ip in ips] if ips else _O(h,p,f,t,pr,fl)
def install():
    socket.getaddrinfo = _g
    try: import aiohttp.resolver; aiohttp.resolver.DefaultResolver = aiohttp.resolver.ThreadedResolver
    except Exception: pass
