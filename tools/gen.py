import os, sys, base64
OUT, FONTDIR = sys.argv[1], sys.argv[2]
ACC = "#FF5A36"      # accent
BG = "#07070A"; FG = "#F4F4F5"; SUB = "#9A9AA3"; DIM = "#55555E"; LINE = "#1E1E25"; CARD = "#101015"

def fontface():
    css = ""
    for fam, w, f in [("SG",500,"sg500"),("SG",700,"sg700"),("JB",400,"jb400"),("JB",700,"jb700")]:
        p = f"{FONTDIR}/{f}.woff2"
        if os.path.exists(p):
            b = base64.b64encode(open(p,"rb").read()).decode()
            css += f"@font-face{{font-family:{fam};font-weight:{w};src:url(data:font/woff2;base64,{b}) format('woff2')}}"
    return css
SANS = "SG, 'Space Grotesk', -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "JB, 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
def esc(t): return t.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

STYLE = """
.s{font-family:%s}.m{font-family:%s}
.in{animation:in .7s cubic-bezier(.2,.7,.2,1) both}
.drop{animation:drop .6s cubic-bezier(.2,.7,.2,1) both}
.up{animation:up .7s cubic-bezier(.2,.7,.2,1) both}
.blink{animation:blink 1.1s steps(1) infinite}
.ring{stroke-dasharray:100;animation:ring 2.4s cubic-bezier(.4,0,.2,1) .3s both}
@keyframes in{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes drop{from{opacity:0;transform:translateY(-26px)}to{opacity:1;transform:none}}
@keyframes up{from{opacity:0;transform:translateY(40px)}to{opacity:1;transform:none}}
@keyframes blink{50%%{opacity:0}}
@keyframes ring{from{stroke-dashoffset:100}to{stroke-dashoffset:22}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
""" % (SANS, MONO)

import json
STATS_FILE = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "chars" else os.path.join(OUT, "stats.json")
with open(STATS_FILE) as _f:
    DATA = json.load(_f)
M = DATA["modules"]
def fmt(n): return f"{n:,}"
def k(n): return f"{n // 1000}K+" if n >= 10000 else f"{n // 100 / 10:.1f}K" if n >= 1000 else str(n)
def tens(n): return f"{n // 10 * 10}+" if n >= 20 else str(n)
TOTAL = sum(v["downloads"] for v in M.values())
STARS = sum(v["stars"] for v in M.values())
COMMITS = DATA.get("commits", 0)
MODS = [("Duo Status Bar","duostatusbar",fmt(M["duo"]["downloads"]),"One animated ring for battery and signal"),
        ("Auto Expand","autoexpand",fmt(M["autoexpand"]["downloads"]),"Opens notifications for you, everywhere"),
        ("Apple Fonts & Emoji","AppleFonts",fmt(M["fonts"]["downloads"]),"SF Pro, SF Arabic and Apple emoji"),
        ("Gboard+","gboardplus",fmt(M["gboard"]["downloads"]),"Clipboard vault and trackpad for Gboard")]
STATS = [(k(TOTAL),"downloads"),(tens(STARS),"GitHub stars"),(k(COMMITS),"commits"),(str(len(M)),"modules shipped")]

def d(t): return f'style="animation-delay:{t:.2f}s"'

def phone(x, y, s=1.0):
    W, H = 330, 640
    g = [f'<g transform="translate({x} {y}) scale({s})">']
    g.append(f'<rect x="0" y="0" width="{W}" height="{H}" rx="48" fill="#0C0C10" stroke="#26262E" stroke-width="2"/>')
    g.append(f'<rect x="12" y="12" width="{W-24}" height="{H-24}" rx="38" fill="#000"/>')
    g.append(f'<rect x="{W/2-44}" y="24" width="88" height="24" rx="12" fill="#0C0C10"/>')
    # status bar
    g.append(f'<text x="36" y="43" class="s" font-size="15" font-weight="700" fill="{FG}">9:41</text>')
    g.append(f'<circle cx="{W-44}" cy="37" r="9" fill="none" stroke="#2A2A33" stroke-width="3.5"/>')
    g.append(f'<circle cx="{W-44}" cy="37" r="9" fill="none" stroke="{ACC}" stroke-width="3.5" stroke-linecap="round" pathLength="100" transform="rotate(-90 {W-44} 37)" class="ring"/>')
    # notifications
    for i,(name,pkg,dl,desc) in enumerate(MODS):
        cy = 80 + i*100
        g.append(f'<g class="drop" {d(0.5+i*0.35)}>')
        g.append(f'<rect x="24" y="{cy}" width="{W-48}" height="86" rx="20" fill="{CARD}" stroke="{LINE}"/>')
        g.append(f'<rect x="38" y="{cy+16}" width="34" height="34" rx="10" fill="{ACC}" fill-opacity="{0.9 if i==0 else 0.18}"/>')
        g.append(f'<text x="55" y="{cy+39}" text-anchor="middle" class="s" font-size="15" font-weight="700" fill="{BG if i==0 else ACC}">{esc(name[0])}</text>')
        g.append(f'<text x="84" y="{cy+31}" class="s" font-size="15" font-weight="700" fill="{FG}">{esc(name)}</text>')
        g.append(f'<text x="{W-38}" y="{cy+31}" text-anchor="end" class="m" font-size="11" fill="{DIM}">now</text>')
        g.append(f'<text x="84" y="{cy+52}" class="s" font-size="12.5" font-weight="500" fill="{SUB}">{esc(dl)} downloads</text>')
        g.append(f'<text x="38" y="{cy+72}" class="s" font-size="11.5" font-weight="500" fill="{DIM}">{esc(desc)}</text>')
        g.append('</g>')
    # keyboard toolbar (Gboard+)
    ky = H-118
    g.append(f'<g class="up" {d(2.1)}>')
    g.append(f'<rect x="24" y="{ky}" width="{W-48}" height="52" rx="16" fill="{CARD}" stroke="{LINE}"/>')
    for k in range(5):
        kx = 44 + k*52
        g.append(f'<rect x="{kx}" y="{ky+14}" width="36" height="24" rx="7" fill="{ACC if k==0 else "#1A1A21"}" fill-opacity="{0.9 if k==0 else 1}"/>')
    g.append('</g>')
    g.append(f'<rect x="{W/2-60}" y="{H-36}" width="120" height="5" rx="2.5" fill="#3A3A44"/>')
    g.append('</g>')
    return "\n".join(g)

def hero(mobile):
    W, H = (720, 1440) if mobile else (1280, 700)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Abdulkarim Alshudukhi, Android and platform engineer. {fmt(TOTAL)} downloads, {STARS} GitHub stars, {fmt(COMMITS)} commits, {len(M)} modules shipped.">']
    s.append(f'<defs><style>{fontface()}{STYLE}</style>'
             f'<radialGradient id="glow" cx="{0.78 if not mobile else 0.5}" cy="{0.5 if not mobile else 0.72}" r="0.55"><stop offset="0" stop-color="{ACC}" stop-opacity="0.20"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></radialGradient>'
             f'<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#14141A" stroke-width="1"/></pattern></defs>')
    s.append(f'<rect width="{W}" height="{H}" rx="28" fill="{BG}"/>')
    s.append(f'<rect width="{W}" height="{H}" rx="28" fill="url(#grid)"/>')
    s.append(f'<rect width="{W}" height="{H}" rx="28" fill="url(#glow)"/>')
    x = 64 if mobile else 80
    y0 = 110
    s.append(f'<g class="in" {d(0)}><text x="{x}" y="{y0}" class="m" font-size="{22 if mobile else 18}" fill="{SUB}"><tspan fill="{ACC}">~/kvmy666</tspan> $ whoami<tspan class="blink" fill="{FG}"> _</tspan></text></g>')
    ns = 108 if mobile else 104
    s.append(f'<g class="in" {d(0.15)}><text x="{x-4}" y="{y0+ns+20}" class="s" font-size="{ns}" font-weight="700" fill="{FG}" letter-spacing="-3">Abdulkarim</text>'
             f'<text x="{x-4}" y="{y0+2*ns+16}" class="s" font-size="{ns}" font-weight="700" fill="{FG}" letter-spacing="-3">Alshudukhi<tspan fill="{ACC}">.</tspan></text></g>')
    ry = y0 + 2*ns + 74
    s.append(f'<g class="in" {d(0.3)}><text x="{x}" y="{ry}" class="m" font-size="{26 if mobile else 22}" font-weight="700" fill="{ACC}">Android &amp; platform engineer</text></g>')
    tl = ["I take apart the parts of Android you’re", "not supposed to touch, then ship them."]
    for i, t in enumerate(tl):
        s.append(f'<g class="in" {d(0.42)}><text x="{x}" y="{ry+46+i*(36 if mobile else 32)}" class="s" font-size="{28 if mobile else 24}" font-weight="500" fill="{SUB}">{esc(t)}</text></g>')
    sy = ry + (180 if mobile else 196)
    if mobile:
        for i,(n,l) in enumerate(STATS):
            c, r = i%2, i//2
            sx, yy = x + c*300, sy + r*120
            s.append(f'<g class="in" {d(0.6+i*0.12)}><text x="{sx}" y="{yy}" class="s" font-size="64" font-weight="700" fill="{FG}" letter-spacing="-1.5">{n}</text><text x="{sx+2}" y="{yy+34}" class="m" font-size="18" fill="{SUB}">{l}</text></g>')
        s.append(phone(W/2-165, sy+170, 1.0))
    else:
        for i,(n,l) in enumerate(STATS):
            sx = x + i*170
            s.append(f'<g class="in" {d(0.6+i*0.12)}><line x1="{sx}" y1="{sy-62}" x2="{sx}" y2="{sy+30}" stroke="{LINE}" stroke-width="2"/>'
                     f'<text x="{sx+18}" y="{sy}" class="s" font-size="52" font-weight="700" fill="{FG}" letter-spacing="-1.5">{n}</text><text x="{sx+20}" y="{sy+28}" class="m" font-size="14" fill="{SUB}">{l}</text></g>')
        s.append(phone(W-330-90, 30, 1.0))
    s.append('</svg>')
    return "\n".join(s)

ROWS = [("io.github.kvmy666.duostatusbar",MODS[0][2],"13+","System UI"),
        ("io.github.kvmy666.autoexpand",MODS[1][2],"15+","System UI"),
        ("AppleFonts",MODS[2][2],"9+","systemless"),
        ("io.github.kvmy666.gboardplus",MODS[3][2],"15+","Gboard")]
def term(mobile):
    W = 720 if mobile else 1280
    lh = 30 if not mobile else 34
    H = 120 + (len(ROWS)*(2 if mobile else 1)+4)*lh + (len(ROWS)*8 if mobile else 0)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Modules: Duo Status Bar {MODS[0][2]} downloads; Auto Expand {MODS[1][2]}; Apple Fonts and Emoji {MODS[2][2]}; Gboard+ {MODS[3][2]}. Total {fmt(TOTAL)}.">']
    s.append(f'<defs><style>{fontface()}{STYLE}</style></defs>')
    s.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="{BG}" stroke="{LINE}" stroke-width="2"/>')
    s.append(f'<path d="M1 60H{W-1}" stroke="{LINE}" stroke-width="2"/>')
    for i,c in enumerate(["#FF5F57","#FEBC2E","#28C840"]):
        s.append(f'<circle cx="{34+i*24}" cy="31" r="7" fill="{c}" fill-opacity="0.85"/>')
    s.append(f'<text x="{W/2}" y="36" text-anchor="middle" class="m" font-size="{16 if mobile else 14}" fill="{DIM}">kvmy666 — adb shell</text>')
    fs = 19 if mobile else 17
    y = 108
    s.append(f'<g class="in" {d(0.1)}><text x="36" y="{y}" class="m" font-size="{fs}" fill="{FG}"><tspan fill="{ACC}">$</tspan> pm list packages --mine</text></g>')
    y += lh*1.5
    if not mobile:
        cols = [36, 560, 760, 920]
        hdr = ["PACKAGE","DOWNLOADS","ANDROID","HOOKS"]
        s.append(f'<g class="in" {d(0.3)}>' + "".join(f'<text x="{cx}" y="{y}" class="m" font-size="13" font-weight="700" fill="{DIM}" letter-spacing="1">{h}</text>' for cx,h in zip(cols,hdr)) + '</g>')
        y += lh
        for i,r in enumerate(ROWS):
            vals = [r[0], r[1], r[2], r[3]]
            fills = [FG, ACC, SUB, SUB]
            s.append(f'<g class="in" {d(0.5+i*0.18)}>' + "".join(f'<text x="{cx}" y="{y}" class="m" font-size="{fs}" font-weight="{700 if j==1 else 400}" fill="{fl}">{esc(v)}</text>' for j,(cx,v,fl) in enumerate(zip(cols,vals,fills))) + '</g>')
            y += lh
    else:
        for i,r in enumerate(ROWS):
            s.append(f'<g class="in" {d(0.4+i*0.18)}><text x="36" y="{y}" class="m" font-size="{fs}" fill="{FG}">{esc(r[0])}</text>'
                     f'<text x="36" y="{y+lh-4}" class="m" font-size="{fs-2}" fill="{SUB}"><tspan fill="{ACC}" font-weight="700">{r[1]}</tspan> downloads · Android {r[2]} · {r[3]}</text></g>')
            y += 2*lh + 8
        y -= lh*0.4
    y += lh*0.6
    s.append(f'<g class="in" {d(1.3)}><text x="36" y="{y}" class="m" font-size="{fs}" fill="{SUB}"><tspan fill="{ACC}">$</tspan> echo $TOTAL <tspan fill="{FG}" font-weight="700">{fmt(TOTAL)} downloads</tspan><tspan class="blink" fill="{FG}"> _</tspan></text></g>')
    s.append('</svg>')
    H2 = int(y + 44)
    out = "\n".join(s).replace(f'height="{H}" viewBox="0 0 {W} {H}"', f'height="{H2}" viewBox="0 0 {W} {H2}"', 1).replace(f'height="{H-2}" rx="22"', f'height="{H2-2}" rx="22"', 1)
    return out

def alltext():
    import io
    return hero(False)+hero(True)+term(False)+term(True)

if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "chars":
        import re
        t = re.sub(r"<[^>]+>", " ", alltext().replace("&amp;","&").replace("&lt;","<").replace("&gt;",">"))
        print("".join(sorted(set(t))))
        sys.exit()
    os.makedirs(OUT, exist_ok=True)
    open(f"{OUT}/hero.svg","w").write(hero(False))
    open(f"{OUT}/hero-mobile.svg","w").write(hero(True))
    open(f"{OUT}/modules.svg","w").write(term(False))
    open(f"{OUT}/modules-mobile.svg","w").write(term(True))
    print("ok")
