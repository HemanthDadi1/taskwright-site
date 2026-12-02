"""Generates the subject-pattern card backgrounds in assets/site.css (between the MOTIFS markers).
Run: python3 motifs.py   (edit a motif or the MAP, then rerun; build.py does not need to run)."""
import random, re
import xml.etree.ElementTree as ET
from urllib.parse import quote
INK = 'stroke="#111" stroke-opacity=".2" fill="none" stroke-width="1.2" stroke-linecap="round"'
OR = 'fill="#ff5f1f" fill-opacity=".55"'
ORS = 'stroke="#ff5f1f" stroke-opacity=".6" fill="none" stroke-width="1.6" stroke-linecap="round"'

def receipt():
    r = random.Random(1); o = []
    for y in range(28, 300, 22):
        if y % 110 < 22: o.append(f'<path d="M20 {y}H380" {INK} stroke-dasharray="3 5"/>'); continue
        o.append(f'<path d="M24 {y}H{60+r.randint(20,140)}M{330-r.randint(0,30)} {y}H376" {INK}/>')
    o.append(f'<path d="M300 270H376" {ORS} stroke-width="3"/>')
    return o
def menu():
    r = random.Random(2); o = [f'<circle cx="345" cy="45" r="70" {INK}/><circle cx="345" cy="45" r="52" {INK}/>']
    for y in range(40, 300, 30):
        a = 40 + r.randint(30, 110)
        o.append(f'<path d="M24 {y}H{a}M{a+10} {y}H330" {INK}/><path d="M{a+10} {y}H330" stroke="#fff" stroke-width="2" stroke-dasharray="2 5"/><path d="M342 {y}H376" {INK}/>')
    o.append(f'<circle cx="345" cy="45" r="5" {OR}/>')
    return o
def calendar():
    o = []
    for c in range(7):
        for w in range(5):
            x, y = 18 + c*54, 30 + w*54
            o.append(f'<rect x="{x}" y="{y}" width="46" height="46" rx="6" {INK}/>')
    o.append(f'<rect x="234" y="138" width="46" height="46" rx="6" {OR} fill-opacity=".3"/><circle cx="257" cy="161" r="5" {OR}/>')
    o += [f'<circle cx="{x}" cy="{y}" r="3" fill="#111" fill-opacity=".22"/>' for x, y in [(95,107),(149,215),(311,53),(41,269),(365,215)]]
    return o
def floorplan():
    W = 'stroke="#111" stroke-opacity=".22" fill="none" stroke-width="3"'
    return [f'<path d="M20 20H380V280H20Z M190 20V120 M190 165V280 M20 150H120 M160 150H190 M190 200H300 M340 200H380" {W}/>',
            f'<path d="M120 150A40 40 0 0 1 160 110 M300 200A40 40 0 0 0 340 160" {INK} stroke-dasharray="3 4"/>',
            f'<path d="M80 17V23M100 17V23M260 277V283M290 277V283" {INK}/>',
            f'<circle cx="285" cy="95" r="6" {OR}/><circle cx="285" cy="95" r="14" {ORS} stroke-width="1"/>']
def blueprint():
    o = [f'<path d="M0 {y}H400" {INK} stroke-opacity=".08"/>' for y in range(0, 300, 20)]
    o += [f'<path d="M{x} 0V300" {INK} stroke-opacity=".08"/>' for x in range(0, 400, 20)]
    o += [f'<path d="M{x} 14V{24 if x%50 else 32}" {INK}/>' for x in range(20, 390, 10)]
    o.append(f'<path d="M60 268H340M60 260V276M340 260V276" {ORS} stroke-width="1.2"/>')
    return o
def code():
    r = random.Random(4); o = [f'<rect x="16" y="16" width="368" height="268" rx="10" {INK}/><path d="M16 44H384" {INK}/>',
        '<circle cx="34" cy="30" r="4" fill="#111" fill-opacity=".18"/><circle cx="48" cy="30" r="4" fill="#111" fill-opacity=".18"/><circle cx="62" cy="30" r="4" fill="#111" fill-opacity=".18"/>']
    ind = 0
    for y in range(66, 280, 18):
        ind = max(0, min(3, ind + r.choice([-1, 0, 0, 1])))
        x = 40 + ind*22; o.append(f'<path d="M{x} {y}H{x+r.randint(40,180)}" {INK} stroke-width="4" stroke-opacity=".12"/>')
    o.append(f'<path d="M210 228V244" {ORS} stroke-width="2.4"/>')
    return o
def wave():
    r = random.Random(5); o = []
    for i, x in enumerate(range(14, 400, 12)):
        h = 8 + abs(r.gauss(0, 1)) * 34 * (1 - abs(x-200)/260)
        o.append(f'<path d="M{x} {150-h:.0f}V{150+h:.0f}" {ORS if 15<i<19 else INK} stroke-width="4"/>')
    o.append(f'<path d="M340 40A30 30 0 0 1 370 70M340 18A52 52 0 0 1 392 70" {INK}/>')
    return o
def network():
    r = random.Random(6); hub = (200, 150); pts = [(r.randint(20,380), r.randint(20,280)) for _ in range(14)]
    o = [f'<path d="M{hub[0]} {hub[1]}L{x} {y}" {INK} stroke-dasharray="4 5"/>' for x, y in pts[:8]]
    o += [f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" {INK} stroke-opacity=".12"/>' for a, b in zip(pts[8:], pts[:6])]
    o += [f'<circle cx="{x}" cy="{y}" r="6" fill="#fff" {INK}/>' for x, y in pts]
    o.append(f'<circle cx="200" cy="150" r="9" {OR}/><circle cx="200" cy="150" r="20" {ORS} stroke-width="1"/>')
    return o
def document():
    o = []
    for dx, dy in [(40, 40), (24, 24)]:
        o.append(f'<rect x="{dx+150}" y="{dy}" width="190" height="250" rx="4" fill="#fff" fill-opacity=".35" {INK}/>')
    o += [f'<path d="M196 {y}H{350 if y%3 else 320}" {INK} stroke-opacity=".16"/>' for y in range(64, 230, 16)]
    o.append(f'<path d="M200 252c14-18 22 6 34-6s16-10 26 2" {INK}/><path d="M40 60l14 14 26-30M40 130l14 14 26-30" {INK}/><path d="M40 200l14 14 26-30" {ORS}/>')
    return o
def chat():
    o = []
    for i, (y, w) in enumerate([(26, 170), (86, 130), (146, 200), (206, 150)]):
        x = 24 if i % 2 == 0 else 376 - w
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="44" rx="22" {INK}/>')
    o.append(f'<rect x="24" y="262" width="76" height="34" rx="17" {INK}/>' + "".join(f'<circle cx="{c}" cy="279" r="4" {OR}/>' for c in (46, 62, 78)))
    return o
def shelf():
    r = random.Random(8); o = []
    for y in (90, 180, 270):
        o.append(f'<path d="M10 {y}H390" {INK} stroke-width="2"/>'); x = 22
        while x < 360:
            w, h = r.randint(22, 52), r.randint(30, 62)
            o.append(f'<rect x="{x}" y="{y-h-2}" width="{w}" height="{h}" rx="3" {OR if (x,y)==(22,180) else INK} {"fill-opacity=\".3\"" if (x,y)==(22,180) else ""}/>'); x += w + r.randint(6, 16)
    return o
def flow():
    d = "M-10 70H120Q140 70 140 90V200Q140 220 160 220H300Q320 220 320 200V130"
    return [f'<path d="{d}" {INK} stroke-dasharray="5 5"/>'] + [f'<circle cx="{x}" cy="{y}" r="5" fill="#fff" {INK}/>' for x, y in ((140,90),(140,200))] + [f'<circle cx="320" cy="130" r="6" {OR}/><circle cx="320" cy="130" r="12" {ORS} stroke-width="1"/>']

MOTIFS = dict(receipt=receipt, menu=menu, calendar=calendar, floorplan=floorplan, blueprint=blueprint, code=code, wave=wave, network=network, document=document, chat=chat, shelf=shelf, flow=flow)
# card -> motif. Keys: industry / solution / service ids; s0..s5 are the home Who-we-help tiles in industry order.
MAP = {"retail":"receipt","restaurants":"menu","clinics":"calendar","real-estate":"floorplan","services":"blueprint","startups":"code",
       "never-miss-a-lead":"wave","smart-retail":"shelf","connected-business":"network","front-desk":"calendar","paperwork":"document","online-ordering":"receipt","support-desk":"chat",
       "s-agentic-ai":"flow","s-mcp":"network","s-call-agents":"wave","s-chatbots":"chat","s-pos":"receipt","s-web-apps":"code"}
HOME = ["retail","restaurants","clinics","real-estate","services","startups"]

def dedupe(tag):
    # later attributes win, so callers can override the shared INK/OR/ORS styles
    attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', tag)); name = re.match(r"<(\w+)", tag).group(1)
    return f"<{name} " + " ".join(f'{k}="{v}"' for k, v in attrs.items()) + "/>"
def svg(parts):
    body = re.sub(r"<\w+ [^>]*/>", lambda m: dedupe(m.group(0)), "".join(parts))
    ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{body}</svg>')  # fails loudly on bad markup
    parts = [body]
    return 'url("data:image/svg+xml,' + quote(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice">{"".join(parts)}</svg>') + '")'
css = ["/* MOTIFS start: generated by motifs.py, each card's background is a faint drawing of its subject */",
       ":root{" + ";".join(f"--m-{k}:{svg(f())}" for k, f in MOTIFS.items()) + "}",
       ".ftile,.shot .seam,.sprev{isolation:isolate;overflow:hidden}",
       '.ftile::before,.shot .seam::before,.sprev::before{content:"";position:absolute;inset:0;z-index:-2;pointer-events:none;border-radius:inherit;opacity:.55;background:var(--motif,var(--m-flow)) center/cover no-repeat;'
       "-webkit-mask-image:radial-gradient(130% 120% at 50% 50%,#000 35%,transparent 90%);mask-image:radial-gradient(130% 120% at 50% 50%,#000 35%,transparent 90%)}"]
css += [f"details#{k}{{--motif:var(--m-{m})}}" for k, m in MAP.items()]
css += [f".shot.s{i}{{--motif:var(--m-{MAP[k]})}}" for i, k in enumerate(HOME)]
css.append("/* MOTIFS end */")
assert set(MAP.values()) <= set(MOTIFS)
p = "assets/site.css"; s = open(p).read()
s = re.sub(r"/\* card backgrounds: a faint workflow trace.*?\n(?:.*\n)*?\.ftile::before,\.shot \.seam::before,\.sprev::before\{[^\n]*\n", "", s)
s = re.sub(r"/\* MOTIFS start.*?/\* MOTIFS end \*/\n", "", s, flags=re.S)
open(p, "w").write(s.rstrip("\n") + "\n" + "\n".join(css) + "\n")
print("motifs written")
