import json, shutil, subprocess, urllib.error, urllib.request

PROVIDER_URLS = {
    "openrouter": "https://openrouter.ai/api/v1/chat/completions",
    "groq": "https://api.groq.com/openai/v1/chat/completions",
    "openai": "https://api.openai.com/v1/chat/completions",
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
}

def extract_keys(cfg: dict) -> dict:
    t = cfg.get("town", {})
    tp = (t.get("provider") or "").lower()
    tk = (t.get("api_key") or "").strip()
    keys = {
        "gemini": (cfg.get("gemini_api_key") or (tk if tp == "gemini" else "") or "").strip(),
        "groq": (cfg.get("groq_api_key") or (tk if tp == "groq" else "") or "").strip(),
        "openrouter": (cfg.get("openrouter_api_key") or (tk if tp == "openrouter" else "") or "").strip(),
        "openai": (cfg.get("openai_api_key") or (tk if tp == "openai" else "") or "").strip(),
    }
    return {k: ("" if "PUT-YOUR-KEY" in v else v) for k, v in keys.items()}

def raw_chat(url: str, key: str, model: str, msgs: list, tools=None, prov="openrouter", port=4700, timeout=45, max_tokens=None):
    body = {"model": model, "messages": msgs}
    if "gpt-6" not in model.lower():
        body["temperature"] = 0.35
    if max_tokens is not None:
        body["max_tokens"] = max_tokens
    if tools:
        body["tools"] = tools
    hdrs = {"Content-Type": "application/json", "Authorization": f"Bearer {key}", "User-Agent": "MyAIVillage/1.0"}
    if prov == "openrouter":
        hdrs.update({"HTTP-Referer": f"http://localhost:{port}", "X-Title": "My AI Village"})
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=hdrs, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")[:220]
        raise RuntimeError(f"HTTP {e.code} ({prov}:{model}): {detail}") from e

def _run_claude_cli(msgs: list, cwd: str):
    if not shutil.which("claude"):
        raise RuntimeError("claude CLI not in PATH")
    prompt = "\n\n".join(f"{m['role'].upper()}: {m['content']}" for m in msgs if isinstance(m.get("content"), str))
    res = subprocess.run(["claude", "-p", prompt], cwd=cwd, capture_output=True, text=True, timeout=60)
    if res.returncode != 0 or not res.stdout.strip():
        raise RuntimeError((res.stderr or res.stdout or "claude CLI failed").strip()[:200])
    return res.stdout.strip()

CLAUDE_TOOLS = ["WebSearch", "WebFetch", "Read", "Glob", "Grep"]  # read-only for now; Part 3 adds edits/commands behind a confirmation

def claude_available() -> bool:
    return bool(shutil.which("claude"))

def claude_brain(prompt: str, system: str, cwd: str, *, model: str = "sonnet", add_dirs=None, timeout: int = 150) -> str:
    """Ask Claude Code (claude -p) using the signed-in Claude plan. It can search the web and read files, nothing else."""
    if not claude_available():
        raise RuntimeError("claude CLI not in PATH")
    cmd = ["claude", "-p", prompt, "--output-format", "json", "--model", model, "--system-prompt", system,
           "--tools", *CLAUDE_TOOLS, "--allowedTools", *CLAUDE_TOOLS, "--permission-mode", "dontAsk",
           "--no-session-persistence", "--strict-mcp-config"]
    for d in add_dirs or []:
        cmd += ["--add-dir", d]
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    try:
        d = json.loads(res.stdout)
    except Exception:
        raise RuntimeError((res.stderr or res.stdout or "claude CLI failed").strip()[:200])
    if d.get("is_error") or not (d.get("result") or "").strip():
        raise RuntimeError(str(d.get("result") or d.get("subtype") or "claude returned nothing")[:200])
    return d["result"].strip()

def call_stacked(cfg: dict, msgs: list, *, pref_prov=None, pref_model=None, vision=False, allow_fallback=True, cwd=".", port=4700):
    keys = extract_keys(cfg)
    t = cfg.get("town", {})
    p0 = (pref_prov or t.get("provider") or "gemini").lower()
    m0 = pref_model or (t.get("vision_model") if vision else t.get("model")) or "gemini-3.6-flash"
    chain = [(p0, m0)]

    if allow_fallback:
        if not vision:
            chain += [
                ("groq", "openai/gpt-oss-120b"),
                ("groq", "openai/gpt-oss-20b"),
                ("gemini", "gemini-3.6-flash"),
                ("gemini", "gemini-3.5-flash-lite"),
                ("openrouter", "openrouter/free"),
            ]
        else:
            chain += [
                ("gemini", "gemini-3.6-flash"),
                ("openrouter", "qwen/qwen3.8-27b:free"),
                ("openrouter", "google/gemma-4-31b-it:free"),
            ]

    seen, errors = set(), []
    for prov, model in chain:
        if (prov, model) in seen:
            continue
        seen.add((prov, model))
        try:
            if prov == "claude_pro":
                if vision:
                    continue
                return _run_claude_cli(msgs, cwd), "claude_pro:claude-pro"
            key = keys.get(prov, "")
            if not key:
                continue
            data = raw_chat(PROVIDER_URLS[prov], key, model, msgs, prov=prov, port=port, timeout=30 if (prov, model) == chain[0] else 15)
            return data["choices"][0]["message"]["content"].strip(), f"{prov}:{model}"
        except Exception as e:
            errors.append(str(e))
    raise RuntimeError(" | ".join(errors[-3:]) if errors else "No API keys configured.")

def test_all_lanes(cfg: dict, port=4700) -> dict:
    keys = extract_keys(cfg)
    out = {}
    checks = [
        ("gemini", "gemini-3.6-flash"),
        ("groq", "openai/gpt-oss-20b"),
        ("openrouter", "openrouter/free"),
    ]
    for prov, model in checks:
        k = keys.get(prov, "")
        if not k:
            out[prov] = "not configured"
            continue
        try:
            raw_chat(PROVIDER_URLS[prov], k, model, [{"role": "user", "content": "ping"}], prov=prov, port=port, timeout=15, max_tokens=5)
            out[prov] = f"OK ({model})"
        except Exception as e:
            out[prov] = str(e)[:120]
    out["claude_pro"] = "OK (CLI found)" if shutil.which("claude") else "not installed"
    sb = (cfg.get("shadow", {}).get("api_base") or "").strip()
    out["shadow"] = f"URL set ({sb[:36]}...)" if sb else "offline (optional)"
    return out
