"""Fill AA_Letter_Jamesv4.docx: python3 fillLetter.py TEMPLATE OUT "line1|line2|line3" "Greeting," "para 1|para 2"
Recipient lines go in the fixed To-address box (max 4). Body paragraphs replace the template's placeholders."""
import re, sys, shutil, os, subprocess, tempfile
from xml.sax.saxutils import escape
src, out, recip, greet, body = sys.argv[1], sys.argv[2], sys.argv[3].split('|'), sys.argv[4], sys.argv[5].split('|')
if len(recip) > 4: sys.exit('To address is limited to 4 lines')
w = tempfile.mkdtemp()
subprocess.run(['unzip', '-oq', src, '-d', w], check=True)
p = f'{w}/word/document.xml'; d = open(p, encoding='utf-8').read()
# To-address box: keep the first framed paragraph's formatting, swap the lines
s0 = d.index('<w:sdtContent>') + len('<w:sdtContent>'); s1 = d.index('</w:sdtContent>')
first = re.match(r'<w:p>.*?</w:p>', d[s0:s1], re.S).group(0)
ppr = re.search(r'<w:pPr>.*?</w:pPr>', first, re.S).group(0)
rpr = re.search(r'<w:r><w:rPr>(.*?)</w:rPr>', first, re.S).group(1)
def para(t, ppr_, rpr_):
    r = f'<w:r><w:rPr>{rpr_}</w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>' if t else ''
    return f'<w:p>{ppr_}{r}</w:p>'
d = d[:s0] + ''.join(para(t, ppr, rpr) for t in recip) + d[s1:]
# Body: everything between the To box and the signature block ("Thanks,")
b0 = d.index('</w:sdt>') + len('</w:sdt>')
b1 = d.rfind('<w:p ', 0, d.index('<w:t>Thanks,</w:t>'))
b1 = d.rfind('<w:p ', 0, b1)  # keep the blank line above "Thanks,"
BR = '<w:rFonts w:ascii="Aptos" w:hAnsi="Aptos" w:cs="Arial"/>'
bp = f'<w:pPr><w:rPr>{BR}</w:rPr></w:pPr>'
new = para(greet, bp, BR) + para('', bp, BR)
for i, t in enumerate(body):
    new += para(t, bp, BR) + (para('', bp, BR) if i < len(body) - 1 else '')
d = d[:b0] + new + d[b1:]
open(p, 'w', encoding='utf-8').write(d)
if os.path.exists(out): os.remove(out)
subprocess.run(f'cd "{w}" && zip -XDqr "{os.path.abspath(out)}" . -x ".*"', shell=True, check=True)
shutil.rmtree(w); print('built', out)
