#!/usr/bin/env python3
"""Build the Yoga Sutra book: data/*.txt -> book.html -> PDF (via Chrome)."""
import math, pathlib, re, subprocess, sys, html
R = pathlib.Path(__file__).resolve().parent
LANGS = [("hi","हिन्दी","Hindi"),("mag","मगही","Magahi"),("bho","भोजपुरी","Bhojpuri"),("mai","मैथिली","Maithili"),
 ("bn","বাংলা","Bengali"),("as","অসমীয়া","Assamese"),("or","ଓଡ଼ିଆ","Odia"),("ne","नेपाली","Nepali"),
 ("mr","मराठी","Marathi"),("kok","कोंकणी","Konkani"),("gu","ગુજરાતી","Gujarati"),("pa","ਪੰਜਾਬੀ","Punjabi"),
 ("doi","डोगरी","Dogri"),("sd","सिन्धी","Sindhi"),("ta","தமிழ்","Tamil"),("te","తెలుగు","Telugu"),
 ("kn","ಕನ್ನಡ","Kannada"),("ml","മലയാളം","Malayalam"),("ur","اردو","Urdu"),("ks","کٲشُر","Kashmiri"),
 ("sat","ᱥᱟᱱᱛᱟᱲᱤ","Santali"),("brx","बर'","Bodo"),("mni","ꯃꯤꯇꯩꯂꯣꯟ","Manipuri"),("en","English","")]
PADA = {1:("समाधिपादः","Samādhi Pāda","On Absorption","समाधिपाद",51,"प्रथमः"),
        2:("साधनपादः","Sādhana Pāda","On Practice","साधनपाद",55,"द्वितीयः"),
        3:("विभूतिपादः","Vibhūti Pāda","On Powers","विभूतिपाद",55,"तृतीयः"),
        4:("कैवल्यपादः","Kaivalya Pāda","On Freedom","कैवल्यपाद",34,"चतुर्थः")}
AUTHOR = ("शुभम कुमार सिंह","सहायक प्राध्यापक, एस-व्यास","Shubham Kumar Singh","Assistant Professor, S-VYASA")
dn = lambda n: str(n).translate(str.maketrans("0123456789","०१२३४५६७८९"))

def load():
    out = []
    for f in sorted((R/"data").glob("*.txt")):
        for line in f.read_text("utf8").splitlines():
            if not line.strip(): continue
            if line.startswith("# "):
                p, n = map(int, line[2:].split(".")); cur = {"p":p,"n":n}; out.append(cur)
            else:
                k, v = line.split("|",1)
                if k == "ks": v = v.replace("\u065a","").replace("\u065b","")  # marks absent from Noto Nastaliq
                assert k not in cur, (cur["p"],cur["n"],k); cur[k] = v.strip()
    want = {"sa","tr"} | {l[0] for l in LANGS}
    for s in out:
        miss = want - s.keys(); extra = s.keys() - want - {"p","n"}
        if miss or extra: sys.exit(f"{s['p']}.{s['n']}: missing {miss}, unknown {extra}")
    return sorted(out, key=lambda s:(s["p"],s["n"]))

def notes():
    N = {}
    for f in sorted((R/"notes").glob("*.txt")):
        for line in f.read_text("utf8").splitlines():
            if line.startswith("# "): cur = N.setdefault(tuple(map(int, line[2:].split("."))), {})
            elif line.strip(): k, v = line.split("|",1); cur[k] = v.strip()
    for k, v in N.items():
        if set(v) != {"ch","ce","th","sh","te","se"}: sys.exit(f"notes {k}: {sorted(v)}")
    return N

def petals(n, r0, r1, w, off=0, **a):
    at = " ".join(f'{k.replace("_","-")}="{v}"' for k,v in a.items()); m=(r0+r1)/2
    d = f"M0 {-r0} C{w} {-m*.95} {w*.75} {-r1*.9} 0 {-r1} C{-w*.75} {-r1*.9} {-w} {-m*.95} 0 {-r0}Z"
    return "".join(f'<path d="{d}" transform="rotate({360*i/n+off:.2f})" {at}/>' for i in range(n))

def mandala(ink, fill="none"):
    s = '<svg class="mandala" viewBox="-210 -210 420 420" fill="none">'
    for r,w in ((204,.8),(199,2),(194,.6)): s += f'<circle r="{r}" stroke="{ink}" stroke-width="{w}"/>'
    s += "".join(f'<circle cx="{186*math.cos(t):.1f}" cy="{186*math.sin(t):.1f}" r="2" fill="{ink}"/>' for t in (math.tau*i/72 for i in range(72)))
    s += petals(24,120,178,17,7.5,stroke=ink,stroke_width=.8) + petals(24,112,176,15,0,stroke=ink,stroke_width=1.2,fill=fill)
    s += petals(12,70,134,24,15,stroke=ink,stroke_width=.9,fill=fill) + petals(12,62,124,23,0,stroke=ink,stroke_width=1.5,fill=fill)
    s += petals(12,74,108,11,0,stroke=ink,stroke_width=.6)
    s += f'<circle r="66" stroke="{ink}" stroke-width="2" fill="{fill}"/><circle r="61" stroke="{ink}" stroke-width=".7"/>'
    s += f'<text y="24" text-anchor="middle" font-size="76" fill="{ink}" class="om">ॐ</text></svg>'
    return s

def orn():
    return ('<svg class="orn" viewBox="0 0 300 20"><path d="M0 10H122M178 10H300" stroke="#a9792b" stroke-width=".8"/>'
      '<g fill="#a9792b"><path d="M150 1C156 7 156 13 150 19C144 13 144 7 150 1Z"/><path d="M146 17C136 17 131 12 129 7C137 7 143 10 146 17Z"/>'
      '<path d="M154 17C164 17 169 12 171 7C163 7 157 10 154 17Z"/></g></svg>')

CSS = """
@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}
body{-webkit-print-color-adjust:exact;print-color-adjust:exact;color:#2b1a12;font-family:'Kohinoor Devanagari',sans-serif}
.pg{width:210mm;height:296.9mm;position:relative;overflow:hidden;break-after:page;background:#fbf5e6}
.pg:last-child{break-after:auto}
.sk{font-family:'ITF Devanagari','Devanagari MT','Kohinoor Devanagari',serif}.la{font-family:'Baskerville','Georgia',serif}
.om{font-family:'ITF Devanagari','Kohinoor Devanagari'}
.dark{background:#5a1216;color:#e8c874}
.frame{position:absolute;inset:10mm;border:.7mm solid #d6ab4f}.frame:after{content:'';position:absolute;inset:1.6mm;border:.25mm solid #d6ab4f}
.ctr{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:26mm}
.cover .mandala{width:118mm;margin-bottom:13mm}.cover h1{font-size:47pt;line-height:1.35;font-weight:600}
.cover .la{font-size:19pt;margin-top:4mm;font-style:italic}.cover .sub{font-size:13pt;margin-top:12mm;color:#f3e3b8;line-height:1.7}
.cover .mandala{width:104mm;margin-bottom:9mm}.cover .sub{margin-top:7mm}
.au{margin-top:11mm;line-height:1.5}.au b{display:block;font-size:19pt}.cover .au .la{font-size:13pt;font-style:normal}
.title h4{font-size:21pt;color:#6b161b}
.no .hd .s{font-size:19pt}.no .col{display:block}.no h5{font-size:14pt;color:#9a2b22;font-weight:600;margin-bottom:1.5mm}
.no h6{font-size:12.5pt;color:#6b161b;font-weight:600;margin-bottom:1.5mm}.no .nh p{font-size:11.6pt;line-height:1.68}.no .ne2 p{font-size:12.4pt;line-height:1.5}
.no .st{background:#f4e7c6;border-top:.5mm solid #c79a45;padding:4mm;margin-top:6mm}
.orn{width:70mm;display:block;margin:6mm auto}
.title h1{font-size:40pt;color:#6b161b;line-height:1.4}.title h2{font-weight:400;font-size:21pt}.title p{font-size:12.5pt;line-height:1.9}
.inv h3{color:#8a5a17;font-size:17pt;margin-bottom:4mm}.inv .v{font-size:20pt;line-height:2;color:#6b161b}.inv .t{font-size:12.5pt;line-height:1.8;max-width:135mm;margin-top:5mm}
.toc{padding:42mm 30mm}.toc h3{text-align:center;font-size:27pt;color:#6b161b}
.toc .r{display:flex;justify-content:space-between;align-items:center;border-bottom:.25mm solid #cfae6c;padding:8mm 0}
.toc .r b{font-size:20pt;font-weight:600}.toc .r i{display:block;font-size:12.5pt;color:#75543a}.toc .r span{font-size:14pt;color:#8a5a17}
.pre .hd{margin:9mm 0 5mm}.pre .hd h3{font-size:27pt;color:#6b161b;font-weight:600}.pre .bd{padding:0 10mm;flex:1;min-height:0}
.pre .bd p{font-size:13pt;line-height:1.78;margin-bottom:4mm}.pre .bd.la p{font-size:13pt;line-height:1.5;margin-bottom:3.5mm}
.pre .sg{text-align:right;margin-top:7mm;font-size:12.5pt;line-height:1.6}.pre .sg b{display:block;font-size:16pt;color:#6b161b}
.toc .r{padding:7mm 0}.open .mandala{width:80mm;margin-bottom:12mm}.open h1{font-size:44pt;line-height:1.4}.open .n{font-size:17pt;color:#f3e3b8}.open .la{font-size:17pt;line-height:1.7}
.su{padding:13mm 15mm 14mm;display:flex;flex-direction:column}
.su:before{content:'';position:absolute;inset:7mm;border:.3mm solid #cfae6c}
.hd{text-align:center;position:relative}.hd .k{font-size:12pt;color:#8a5a17}
.hd .s{font-size:27pt;line-height:1.5;font-weight:600;color:#6b161b;margin-top:1mm}
.hd .i{font-size:14pt;font-style:italic;color:#5e4330}.hd .orn{margin:2.5mm auto 3mm;width:62mm}
.cols{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;column-gap:9mm;position:relative}
.cols:before{content:'';position:absolute;left:50%;top:1mm;bottom:1mm;border-left:.25mm solid #dcc48f}
.col{display:flex;flex-direction:column;justify-content:space-between;min-height:0}
.t b{display:block;font-size:8.6pt;line-height:1.35;color:#9a2b22;font-weight:600}.t b i{font:italic 8.4pt Baskerville,serif;color:#8d6a48;margin-left:1.5mm}
.t p{font-size:10.6pt;line-height:1.42}
.ft{position:absolute;bottom:4.2mm;left:0;right:0;text-align:center}.ft span{background:#fbf5e6;padding:0 4mm;font-size:11pt;color:#8a5a17}
.bn p,.as p,.bn b,.as b{font-family:'Kohinoor Bangla'}.gu p,.gu b{font-family:'Kohinoor Gujarati'}.te p,.te b{font-family:'Kohinoor Telugu'}
.or p,.or b{font-family:'Noto Sans Oriya','Oriya Sangam MN'}.pa p,.pa b{font-family:'Gurmukhi Sangam MN'}
.ta p,.ta b{font-family:'Tamil Sangam MN'}.kn p,.kn b{font-family:'Noto Sans Kannada','Kannada Sangam MN'}.ml p,.ml b{font-family:'Malayalam Sangam MN'}
.ta p,.ml p{font-size:10pt}.sat p,.sat b{font-family:'Noto Sans Ol Chiki'}.mni p,.mni b{font-family:'Noto Sans Meetei Mayek'}
.sat p,.mni p{font-size:9.8pt}.en p{font-family:Baskerville,serif;font-size:12pt}.en b{font-family:Baskerville,serif;font-size:10pt}
.ur p,.ks p,.ur b span,.ks b span{font-family:'Noto Nastaliq Urdu'}.ur p,.ks p{direction:rtl;text-align:right;font-size:10pt;line-height:1.95}
"""

def main():
    S = load(); N = notes(); e = html.escape; P = []
    P.append(f'<section class="pg dark cover"><div class="frame"></div><div class="ctr">{mandala("#e2ba5f","#5a1216")}<h1 class="sk">पातञ्जल<br>योगसूत्र</h1><div class="la">The Yoga Sūtras of Patañjali</div><div class="sub">भारत की भाषाओं में<br>हिन्दी और अंग्रेज़ी व्याख्या एवं कथाओं सहित</div><div class="au"><b class="sk">{AUTHOR[0]}</b><span class="la">{AUTHOR[2]}<br><i>{AUTHOR[3]}</i></span></div></div></section>')
    P.append(f'<section class="pg title"><div class="ctr"><h1 class="sk">पातञ्जलयोगसूत्राणि</h1><h2 class="la">The Yoga Sūtras of Patañjali</h2>{orn()}<p>मूल संस्कृत सूत्र, रोमन लिप्यंतरण और<br>मगही एवं भोजपुरी सहित २४ भाषाओं में अनुवाद,<br>हिन्दी और अंग्रेज़ी में व्याख्या एवं कथाएँ</p><p class="la">The Sanskrit text with translations in 24 languages,<br>including Magahi and Bhojpuri,<br>with commentary and stories in Hindi and English</p>{orn()}<p>लेखक</p><h4 class="sk">{AUTHOR[0]}</h4><p>{AUTHOR[1]}</p><p class="la"><b>{AUTHOR[2]}</b><br>{AUTHOR[3]}</p></div></section>')
    P.append(f'<section class="pg inv"><div class="ctr"><h3 class="sk">॥ पतञ्जलि-वन्दना ॥</h3>{orn()}<div class="v sk">योगेन चित्तस्य पदेन वाचां<br>मलं शरीरस्य च वैद्यकेन ।<br>योऽपाकरोत्तं प्रवरं मुनीनां<br>पतञ्जलिं प्राञ्जलिरानतोऽस्मि ॥</div>{orn()}<p class="t">जिन्होंने योग से चित्त का, व्याकरण से वाणी का और आयुर्वेद से शरीर का मल दूर किया, उन मुनिश्रेष्ठ पतञ्जलि को मैं हाथ जोड़कर प्रणाम करता हूँ।</p><p class="t la">With folded hands I bow to Patañjali, best of sages, who removed the impurity of the mind through yoga, of speech through grammar, and of the body through medicine.</p></div></section>')
    pre = [l.rstrip("\n").split("|",1) for l in open(R/"preface.txt", encoding="utf8") if "|" in l]
    for l, head, f, i in (("hi","प्राक्कथन","sk",0), ("en","Preface","la",2)):
        body = "".join(f"<p>{e(t)}</p>" for k, t in pre if k == l)
        P.append(f'<section class="pg su pre"><div class="hd"><h3 class="{f}">{head}</h3>{orn()}</div><div class="bd {"la" if f=="la" else ""}">{body}<div class="sg {f}"><b>{AUTHOR[i]}</b>{AUTHOR[i+1]}</div></div><div class="ft"><span>{dn(len(P)+1)}</span></div></section>')
    rows = f'<div class="r"><div><b class="sk">प्राक्कथन</b><i class="la">Preface</i></div><span>पृष्ठ {dn(len(P)-1)}</span></div>'
    rows += "".join(f'<div class="r"><div><b class="sk">{v[0]}</b><i class="la">{v[1]} · {v[2]}</i></div><span>{dn(v[4])} सूत्र · पृष्ठ @{k}@</span></div>' for k, v in PADA.items())
    P.append(f'<section class="pg toc"><h3 class="sk">विषय-सूची</h3>{orn()}{rows}</section>')
    toc = len(P) - 1
    last = 0
    for s in S:
        v = PADA[s["p"]]
        if s["p"] != last:
            last = s["p"]; P[toc] = P[toc].replace(f"@{last}@", dn(len(P)+1))
            P.append(f'<section class="pg dark open"><div class="frame"></div><div class="ctr">{mandala("#e2ba5f","#5a1216")}<div class="n sk">{v[5]} पादः</div><h1 class="sk">{v[0]}</h1><div class="la">{v[1]}<br><i>{v[2]}</i></div></div></section>')
        def cell(l):
            nm = f'<span>{l[1]}</span>' + (f'<i>{l[2]}</i>' if l[2] else "")
            return f'<div class="t {l[0]}" lang="{l[0]}"><b>{nm}</b><p>{e(s[l[0]])}</p></div>'
        a, b = "".join(map(cell,LANGS[:12])), "".join(map(cell,LANGS[12:]))
        P.append(f'<section class="pg su"><div class="hd"><div class="k sk">{v[3]} · {dn(s["p"])}.{dn(s["n"])}</div><div class="s sk">{e(s["sa"])} <span style="white-space:nowrap">॥{dn(s["n"])}॥</span></div><div class="i la">{e(s["tr"])}</div>{orn()}</div><div class="cols"><div class="col">{a}</div><div class="col">{b}</div></div><div class="ft"><span>{dn(len(P)+1)}</span></div></section>')
        c = N.get((s["p"],s["n"]))
        if c:
            def nc(cls, a, b, x, title, y): return f'<div class="col {cls}"><h5>{a}</h5><p>{e(x)}</p><div class="st"><h5>{b}</h5><h6>{e(title)}</h6><p>{e(y)}</p></div></div>'
            P.append(f'<section class="pg su no"><div class="hd"><div class="k sk">{v[3]} · {dn(s["p"])}.{dn(s["n"])}</div><div class="s sk">{e(s["sa"])}</div>{orn()}</div><div class="cols">{nc("nh","व्याख्या","कथा",c["ch"],c["th"],c["sh"])}{nc("ne2 la","Commentary","Story",c["ce"],c["te"],c["se"])}</div><div class="ft"><span>{dn(len(P)+1)}</span></div></section>')
        else: print("no commentary yet:", s["p"], s["n"])
    # long sutras: shrink the text of that page just enough to fit; flag it if it still does not
    js = ("document.fonts.ready.then(()=>{const over=c=>c.scrollHeight-c.clientHeight;"
          "document.querySelectorAll('.pre .bd').forEach(b=>{if(b.scrollHeight>b.clientHeight+1)b.dataset.overflow=1});document.querySelectorAll('.hd .s').forEach(h=>{h.style.textWrap='balance';let z=parseFloat(getComputedStyle(h).fontSize),n=0;"
          "while(h.scrollWidth>h.clientWidth+1&&n++<60){z*=.98;h.style.fontSize=z+'px'}if(n)h.dataset.shrunk=n});"
          "document.querySelectorAll('.cols').forEach(g=>{const cs=[...g.querySelectorAll('.col')];let k=1;"
          "while(cs.some(c=>over(c)>1)&&k>.7){k-=.01;cs.forEach(c=>[...c.children].forEach(x=>x.style.zoom=k))}"
          "if(k<1)g.dataset.fit=k.toFixed(2);cs.forEach(c=>{if(over(c)>1)c.dataset.overflow=over(c)})});document.body.dataset.done=1})")
    (R/"book.html").write_text(f'<!doctype html><html lang="hi"><meta charset="utf-8"><title>Patanjali Yoga Sutra</title><style>{CSS}</style><body>{"".join(P)}<script>{js}</script></body></html>', "utf8")
    print(len(S), "sutras,", len(P), "pages")

main()
