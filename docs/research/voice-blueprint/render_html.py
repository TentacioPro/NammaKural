"""Render BLUEPRINT.json into a single self-contained HTML page (blueprint.html).

Run after build_blueprint.py: python -I docs/research/voice-blueprint/render_html.py
"""
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "BLUEPRINT.json").read_text(encoding="utf-8"))

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Voice Agent Blueprint</title>
<style>
:root{--bg:#f7f5f0;--fg:#1d1b17;--mute:#6b665c;--line:#ddd7cb;--card:#fff;
--M:#b3261e;--S:#c2410c;--P:#a16207;--B:#1d4ed8;--V:#15803d;--N:#6b7280}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#15140f;--fg:#eeeae0;--mute:#a49e91;--line:#36332b;--card:#1e1c17;
--M:#f2726a;--S:#fb923c;--P:#facc15;--B:#7aa2ff;--V:#4ade80;--N:#9ca3af}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1180px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:28px;margin:0 0 4px}h2{font-size:19px;margin:28px 0 8px}.sub{color:var(--mute);margin:0 0 20px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:16px 0}
.tile{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px}
.tile b{display:block;font-size:24px}.tile span{color:var(--mute);font-size:13px}
.bar{display:flex;height:10px;border-radius:5px;overflow:hidden;background:var(--line);min-width:120px}
.bar i{display:block;height:100%}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top;font-size:14px}
th{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--mute)}
.controls{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.controls input,.controls select{font:inherit;padding:7px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg)}
.controls input{flex:1;min-width:180px}
.c{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin:8px 0}
.c h3{margin:0;font-size:15px;display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
.id{font-family:ui-monospace,monospace;color:var(--mute);font-size:13px}
.st{font-size:12px;font-weight:600;padding:1px 8px;border-radius:999px;border:1px solid currentColor}
.c ul{margin:6px 0 4px 18px;padding:0}.ev{color:var(--mute);font-size:13px;margin:4px 0 0}
.refs{font-size:13px;margin-top:4px}.refs code{font-size:12px}
.old{font-size:12px;color:var(--mute)}
.legend{display:flex;flex-wrap:wrap;gap:12px;font-size:13px;color:var(--mute)}
.legend span::before{content:"";display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;background:var(--k)}
.scroll{overflow-x:auto}
</style></head><body><main>
<h1>Full-stack voice agent blueprint</h1>
<p class="sub">__DATE__ · __TOTAL__ concepts (__GEN__ generic, __DOM__ product-specific) · __CRIT__ criteria · status of open-voice-drafter build 5 from its code and live trace</p>
<div class="tiles">__TILES__</div>
<div class="legend">__LEGEND__</div>
<h2>Layers</h2>
<div class="scroll"><table><thead><tr><th>Layer</th><th>Concepts</th><th>Build 5</th><th>Missing or stub</th></tr></thead><tbody>__LAYERROWS__</tbody></table></div>
<h2>Concepts</h2>
<div class="controls"><input id="q" placeholder="Search concepts, criteria, evidence" aria-label="Search">
<select id="lay" aria-label="Layer"><option value="">All layers</option>__LAYEROPTS__</select>
<select id="st" aria-label="Status"><option value="">All statuses</option>__STOPTS__</select></div>
<div id="list">__CARDS__</div>
</main>
<script>
const q=document.getElementById('q'),lay=document.getElementById('lay'),st=document.getElementById('st');
function f(){const t=q.value.toLowerCase();for(const c of document.querySelectorAll('.c')){
const ok=(!lay.value||c.dataset.l===lay.value)&&(!st.value||c.dataset.s===st.value)&&(!t||c.textContent.toLowerCase().includes(t));
c.style.display=ok?'':'none'}}
[q,lay,st].forEach(e=>e.addEventListener('input',f));
</script></body></html>"""

E = html.escape
S = data["status_codes"]
stats = data["stats"]
order = ["M", "S", "P", "B", "V", "N"]


def bar(counts, total):
    return '<div class="bar">' + "".join(
        f'<i style="width:{100*counts.get(k,0)/total:.1f}%;background:var(--{k})" title="{S[k]}: {counts.get(k,0)}"></i>'
        for k in order if counts.get(k)) + "</div>"


tiles = [(stats["concepts_generic"], "generic concepts"), (stats["criteria_total"], "criteria"),
         (stats["new_generic_without_old_equivalent"], "generic concepts the old 79 never had"),
         (stats["status_generic"].get("M", 0) + stats["status_generic"].get("S", 0), "generic concepts missing or stubbed in build 5"),
         (stats["status_generic"].get("V", 0), "verified with evidence")]
rows = []
for L, info in stats["per_layer"].items():
    n = info["concepts"]
    ms = info["status"].get("M", 0) + info["status"].get("S", 0)
    rows.append(f"<tr><td><b>{L}</b> {E(info['name'])}</td><td>{n}</td><td>{bar(info['status'], n)}</td><td>{ms}</td></tr>")
cards = []
for c in data["concepts"]:
    refs = "".join(f"<div class='refs'>↳ <b>{E(r.get('repo',''))}</b> <code>{E(r.get('path',''))}</code> {E(r.get('note',''))}</div>" for r in c["references"])
    old = f"<span class='old'>old: {', '.join(c['old_concepts'])}</span>" if c["old_concepts"] else "<span class='old'>new</span>"
    cards.append(
        f"<div class='c' data-l='{c['layer']}' data-s='{c['build5_status']}'><h3><span class='id'>{c['id']}</span>{E(c['title'])}"
        f"<span class='st' style='color:var(--{c['build5_status']})'>{E(c['build5_status_name'])}</span>{old}</h3>"
        f"<ul>{''.join(f'<li>{E(x)}</li>' for x in c['criteria'])}</ul>"
        f"<p class='ev'>Build 5: {E(c['build5_evidence'])}</p>{refs}</div>")
out = (PAGE.replace("__DATE__", data["date"]).replace("__TOTAL__", str(stats["concepts_total"]))
       .replace("__GEN__", str(stats["concepts_generic"])).replace("__DOM__", str(stats["concepts_domain"]))
       .replace("__CRIT__", str(stats["criteria_total"]))
       .replace("__TILES__", "".join(f"<div class='tile'><b>{v}</b><span>{E(t)}</span></div>" for v, t in tiles))
       .replace("__LEGEND__", "".join(f"<span style='--k:var(--{k})'>{S[k]}</span>" for k in order))
       .replace("__LAYERROWS__", "".join(rows))
       .replace("__LAYEROPTS__", "".join(f"<option value='{L}'>{L} {E(n)}</option>" for L, n in data["layers"].items()))
       .replace("__STOPTS__", "".join(f"<option value='{k}'>{S[k]}</option>" for k in order))
       .replace("__CARDS__", "".join(cards)))
(HERE / "blueprint.html").write_text(out, encoding="utf-8")
print("wrote", HERE / "blueprint.html", len(out), "bytes")
