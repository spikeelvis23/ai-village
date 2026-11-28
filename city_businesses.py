import json
from pathlib import Path
from core_llm import call_stacked
import orchestrator

def render_businesses_js() -> str:
    bizs = [b for b in orchestrator.get_businesses().get("businesses", []) if b.get("status") in ("live", "ready") or b.get("agents")]
    if not bizs:
        return "window.Village = window.Village || {}; Village.HIRED_CREW = [];\n"
    payload = json.dumps(bizs, ensure_ascii=False)
    return f"""(() => {{
  const V = (window.Village = window.Village || {{}});
  const BIZ = {payload};
  V.HIRED_CREW = V.HIRED_CREW || [];
  const usedTile = (tx, ty) => {{
    if (tx < 1 || ty < 1 || tx >= V.N - 1 || ty >= V.N - 1) return true;
    if (V.isRoad(tx, ty) || (V.isPlaza && V.isPlaza(tx, ty)) || (ty >= 10 && ty <= 13)) return true;
    return [...(V.buildings || []), ...(V.towers || [])].some(b => tx >= b.x - 1 && tx < b.x + b.w + 1 && ty >= b.y - 1 && ty < b.y + b.d + 1);
  }};
  const freeLot = (w = 4, d = 4) => {{
    for (let y = 2; y < V.N - d - 1; y += 2) for (let x = 2; x < V.N - w - 1; x += 2) {{
      let ok = true;
      for (let dy = 0; dy < d && ok; dy++) for (let dx = 0; dx < w && ok; dx++) if (usedTile(x + dx, y + dy)) ok = false;
      if (ok) return [x, y];
    }}
    return [42, 42];
  }};
  BIZ.forEach((bz, bi) => {{
    const agents = bz.agents || [];
    const names = agents.map(a => a.name).join(', ') || 'Staffing';
    let b = (V.buildings || []).find(x => x.id === bz.building_id);
    if (b) {{
      b.name = bz.name || b.name;
      b.resident = names;
      b.role = bz.app_url ? 'Live Business · Interactive App' : 'Live Business';
      b.status = `${{(bz.status || 'live').toUpperCase()}} · ${{agents.length}} hired agent(s) on duty.`;
      b.app_url = bz.app_url || '';
      b.agents = agents;
    }} else {{
      const [lx, ly] = freeLot(4, 4);
      const col = ['#00D9F5', '#7FD06A', '#E83FA8', '#E2C27F'][bi % 4];
      b = {{
        id: bz.building_id || ('biz-' + bz.id), name: bz.name || 'New Venture',
        resident: names, role: 'Live Business', department: bz.name || 'Venture',
        status: `${{(bz.status || 'live').toUpperCase()}} · ${{agents.length}} hired agent(s) on duty.`,
        app_url: bz.app_url || '', agents,
        x: lx, y: ly, w: 4, d: 4, h: 95, extra: 45, doorSide: 0, shape: 'station',
        wall: '#1b2230', roof: '#263042', glow: col, glow2: '#E2C27F', neon: col, doorGlow: col, interior: 'finance',
      }};
      V.buildings.push(b);
    }}
    agents.forEach((ag, ai) => {{
      const aid = String(ag.id || ('hired_' + bi + '_' + ai));
      const acc = ag.accent_color || '#00d9f5';
      if (V.LOOKS && !V.LOOKS[aid]) V.LOOKS[aid] = {{ skin: '#5e3c28', trim: acc, glow: acc, shoe: '#1a1a22', shoeAccent: acc, eye: '#2a1a10', hair: 'curls', puff: 1.0, headset: ai % 2 === 0 }};
      if (V.CHARACTERS && !V.CHARACTERS[aid]) V.CHARACTERS[aid] = {{ name: ag.name || aid, role: ag.role || 'Specialist' }};
      V.HIRED_CREW.push({{ id: aid, at: b.id, ring: acc }});
    }});
  }});
}})();
"""

def chat_with_agent(building_id: str, agent_id: str, prompt: str, cfg: dict) -> dict:
    biz = next((b for b in orchestrator.get_businesses().get("businesses", []) if b.get("building_id") == building_id), None)
    if not biz:
        return {"ok": False, "error": "No staffed business found for this building."}
    ag = next((a for a in biz.get("agents", []) if a.get("id") == agent_id), (biz.get("agents") or [None])[0])
    if not ag:
        return {"ok": False, "error": "No hired agents in this building yet."}
    sys_p = f"You are {ag['name']}, {ag.get('role','Specialist')} at {biz['name']}. {ag.get('system_prompt','')} Reply concisely in 2-3 sharp sentences."
    reply, lane = call_stacked(cfg, [{"role": "system", "content": sys_p}, {"role": "user", "content": prompt}], pref_prov="groq", pref_model="openai/gpt-oss-20b")
    return {"ok": True, "agent": ag["name"], "role": ag.get("role", ""), "reply": reply, "lane": lane}
