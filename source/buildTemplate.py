import re, sys, shutil, os, subprocess
from xml.sax.saxutils import escape
src, out = sys.argv[1], sys.argv[2]
recip, greet, body = sys.argv[3].split('|'), sys.argv[4], sys.argv[5].split('|')
guides_visible = len(sys.argv) > 6  # preview build: show guides as normal (unhidden) text
w = '/tmp/lb4'; shutil.rmtree(w, ignore_errors=True); os.makedirs(w)
subprocess.run(['unzip','-oq',src,'-d',w], check=True)
IN = 1440; EMU = 914400
def tw(x): return str(round(x*IN))
def emu(x): return str(round(x*EMU))

# ---------- geometry (inches from top-left of page) ----------
RET = dict(x=0.70, y=0.68, w=3.20, h=0.62)    # return window safe zone
TO  = dict(x=0.70, y=2.53, w=3.60, h=0.70)    # recipient window safe zone, 4 lines
FOLDS = [11/3, 22/3]
BODY_TOP = 3.90                               # body starts below the top fold (3.67)

ARIAL = '<w:rFonts w:ascii="Arial" w:hAnsi="Arial" w:cs="Arial"/><w:sz w:val="22"/><w:szCs w:val="22"/>'
APT11 = '<w:rFonts w:ascii="Aptos" w:hAnsi="Aptos" w:cs="Arial"/><w:sz w:val="22"/><w:szCs w:val="22"/>'
BODY  = '<w:rFonts w:ascii="Aptos" w:hAnsi="Aptos" w:cs="Arial"/>'

def frame(b): return (f'<w:framePr w:w="{tw(b["w"])}" w:h="{tw(b["h"])}" w:hRule="exact" w:wrap="around" '
                      f'w:vAnchor="page" w:hAnchor="page" w:x="{tw(b["x"])}" w:y="{tw(b["y"])}"/>')
def run(t, rf): return f'<w:r><w:rPr>{rf}</w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>' if t else ''
def para(t, rf, ppr='', style=''):
    st = f'<w:pStyle w:val="{style}"/>' if style else ''
    return f'<w:p><w:pPr>{st}{ppr}<w:rPr>{rf}</w:rPr></w:pPr>{run(t, rf)}</w:p>'

_id = [100]
def shape(x, y, wd, ht, geom, color, dash, wpt, behind=1):
    _id[0] += 1
    d = f'<a:prstDash val="{dash}"/>' if dash else ''
    return ('<mc:AlternateContent><mc:Choice Requires="wps"><w:drawing>'
      f'<wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="{251660000+_id[0]}" behindDoc="{behind}" locked="1" layoutInCell="1" allowOverlap="1">'
      '<wp:simplePos x="0" y="0"/>'
      f'<wp:positionH relativeFrom="page"><wp:posOffset>{emu(x)}</wp:posOffset></wp:positionH>'
      f'<wp:positionV relativeFrom="page"><wp:posOffset>{emu(y)}</wp:posOffset></wp:positionV>'
      f'<wp:extent cx="{emu(wd)}" cy="{emu(ht)}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:wrapNone/>'
      f'<wp:docPr id="{_id[0]}" name="Guide {_id[0]}"/><wp:cNvGraphicFramePr/>'
      '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
      '<a:graphicData uri="http://schemas.microsoft.com/office/word/2010/wordprocessingShape"><wps:wsp><wps:cNvSpPr/>'
      f'<wps:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{emu(wd)}" cy="{emu(ht)}"/></a:xfrm>'
      f'<a:prstGeom prst="{geom}"><a:avLst/></a:prstGeom><a:noFill/>'
      f'<a:ln w="{round(wpt*12700)}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>{d}</a:ln></wps:spPr>'
      '<wps:bodyPr/></wps:wsp></a:graphicData></a:graphic></wp:anchor></w:drawing></mc:Choice></mc:AlternateContent>')

# ---------- header ----------
h = open(f'{w}/word/header2.xml', encoding='utf-8').read()
root = h[:h.index('<w:p ')]
logo = re.search(r'<w:drawing>.*?</w:drawing>', h, re.S).group(0)
logo = re.sub(r'<wp:positionV relativeFrom="paragraph"><wp:posOffset>-?\d+</wp:posOffset></wp:positionV>',
              f'<wp:positionV relativeFrom="page"><wp:posOffset>{emu(0.40)}</wp:posOffset></wp:positionV>', logo)
logo = logo.replace('behindDoc="0" locked="0"', 'behindDoc="0" locked="1"')
retf = frame(RET) + '<w:spacing w:line="260" w:lineRule="exact"/>'
hx = ''.join(para(t, ARIAL, retf, 'Header') for t in
             ['James Miller Insurance Agency, Inc.', '4160 Temescal Cyn Rd Ste 206', 'Corona, CA 92883'])
# printing: logo + exact tri-fold marks at the left edge
folds = ''.join(f'<w:r><w:rPr><w:noProof/></w:rPr>{shape(0.25, y, 0.30, 0, "line", "000000", None, 0.75, 0)}</w:r>' for y in FOLDS)
hx += f'<w:p><w:pPr><w:pStyle w:val="Header"/><w:rPr>{ARIAL}</w:rPr></w:pPr><w:r><w:rPr><w:noProof/></w:rPr>{logo}</w:r>{folds}</w:p>'
# non-printing: window guides anchored to a hidden paragraph (visible only with Show/Hide ¶ on)
van = '' if guides_visible else '<w:vanish/>'
g = ''.join(f'<w:r><w:rPr>{van}<w:noProof/></w:rPr>{shape(b["x"]-0.03, b["y"]-0.03, b["w"]+0.06, b["h"]+0.06, "rect", "4F81BD", "dash", 0.75)}</w:r>' for b in (RET, TO))
hx += f'<w:p><w:pPr><w:pStyle w:val="Header"/><w:rPr>{van}{ARIAL}</w:rPr></w:pPr>{g}</w:p>'
open(f'{w}/word/header2.xml','w',encoding='utf-8').write(root + hx + '</w:hdr>')

# ---------- body ----------
d = open(f'{w}/word/document.xml', encoding='utf-8').read()
bs = d.index('<w:body>') + len('<w:body>')
sig = d.index('<w:p w14:paraId="42CD6FAF"')
tof = frame(TO) + '<w:spacing w:line="250" w:lineRule="exact"/>'
toparas = ''.join(para(t, APT11, tof) for t in recip)
sdt = ('<w:sdt><w:sdtPr><w:alias w:val="To address"/><w:tag w:val="ToAddress"/><w:id w:val="770011"/>'
       '<w:lock w:val="sdtLocked"/></w:sdtPr><w:sdtContent>' + toparas + '</w:sdtContent></w:sdt>')
new = sdt + para(greet, BODY) + para('', BODY)
for t in body: new += para(t, BODY) + para('', BODY)
tail = d[sig:].replace('<w:bookmarkEnd w:id="0"/>', '')
tail = tail.replace('<w:t>James Miller</w:t>', '<w:t>James W Miller</w:t>')
tail = tail.replace('<w:t xml:space="preserve">, CPCU </w:t>', '<w:t xml:space="preserve">, CPCU (Lic 0H60275)</w:t>')
tail = tail.replace('<w:t>[</w:t>', '<w:t></w:t>')
tail = tail.replace('<w:t xml:space="preserve">CDI Lic 600733] </w:t>', '<w:t xml:space="preserve">(Lic 6000733)</w:t>')
tail = tail.replace('<w:t>Corona, Ca 92883</w:t>', '<w:t>Corona, CA 92883</w:t>')
tail = tail.replace('w:top="3312"', f'w:top="{tw(BODY_TOP)}"')
d = d[:bs] + new + tail
open(f'{w}/word/document.xml','w',encoding='utf-8').write(d)
rel = f'{w}/word/_rels/document.xml.rels'
rt=open(rel).read().replace('tel:%28714%29%20569-9999', 'tel:%28951%29%20777-2449')
open(rel,'w').write(rt)
if os.path.exists(out): os.remove(out)
subprocess.run(f'cd {w} && zip -XDqr "{os.path.abspath(out)}" . -x ".*"', shell=True, check=True)
print('built', out)
