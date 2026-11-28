import json, os, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXCLUDED = {".git", "node_modules", "viewer", "backup", "shadow", "chrome-sensor", "__pycache__"}
WIKI_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")

def build():
    files = []
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = sorted(d for d in dns if d not in EXCLUDED and not d.startswith("."))
        for fn in sorted(fns):
            if fn.lower().endswith(".md"):
                files.append(Path(dp) / fn)
    nodes, texts, stem_map, title_map = [], [], {}, {}
    for idx, p in enumerate(files):
        txt = p.read_text(encoding="utf-8", errors="replace")
        rel = p.relative_to(ROOT)
        title = next((l[2:].strip() for l in txt.splitlines() if l.strip().startswith("# ")), p.stem)
        clean = re.sub(r"\s+", " ", txt).strip()
        nodes.append({
            "id": idx, "label": p.stem, "title": title,
            "group": rel.parts[0] if len(rel.parts) > 1 else "root",
            "path": str(rel),
            "bytes": p.stat().st_size,
            "excerpt": clean[:700] + ("..." if len(clean) > 700 else ""),
        })
        texts.append(txt)
        stem_map.setdefault(p.stem.lower(), []).append(idx)
        title_map.setdefault(title.lower(), []).append(idx)

    links_set, wl_map = set(), {}
    for idx, txt in enumerate(texts):
        low = txt.lower()
        for j, o in enumerate(nodes):
            if idx == j: continue
            cl, ct = o["label"].lower(), o["title"].lower()
            if (len(cl) >= 4 and re.search(rf"\b{re.escape(cl)}\b", low)) or (len(ct) >= 4 and re.search(rf"\b{re.escape(ct)}\b", low)):
                links_set.add(tuple(sorted((idx, j))))
        for wl in WIKI_RE.findall(txt):
            k = wl.strip().lower()
            wl_map.setdefault(k, set()).add(idx)
            for tid in stem_map.get(k, []) + title_map.get(k, []):
                if tid != idx: links_set.add(tuple(sorted((idx, tid))))
    for ids in wl_map.values():
        s = sorted(ids)
        for a in range(len(s)):
            for b in range(a + 1, len(s)): links_set.add((s[a], s[b]))

    out = ROOT / "viewer" / "graph-data.js"
    out.parent.mkdir(exist_ok=True)
    out.write_text("const GRAPH = " + json.dumps({"nodes": nodes, "links": [{"source": a, "target": b} for a, b in sorted(links_set)]}, indent=2) + ";\n", encoding="utf-8")
    print(f"Indexed {len(nodes)} notes, {len(links_set)} links -> {out}")

if __name__ == "__main__":
    build()
