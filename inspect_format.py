"""Deep inspection of PRESENTATION1 FORMAT.pptx — outputs to inspect_out.txt"""
from pptx import Presentation
from pptx.util import Pt, Inches, Emu
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from lxml import etree
import sys, io

out = io.StringIO()

def p(*args, **kwargs):
    print(*args, **kwargs, file=out)

prs = Presentation("PRESENTATION1 FORMAT.pptx")

p("=== SLIDE SIZE ===")
p(f"W={prs.slide_width.inches:.3f}in  H={prs.slide_height.inches:.3f}in")

p("\n=== LAYOUTS ===")
for i, lay in enumerate(prs.slide_layouts):
    p(f"  {i}: '{lay.name}'")

p(f"\n=== SLIDES ({len(prs.slides)}) ===")
for si, slide in enumerate(prs.slides):
    p(f"\n{'='*50}\nSLIDE {si+1}\n{'='*50}")
    try:
        bg_col = slide.background.fill.fore_color.rgb
        p(f"BG color: #{bg_col}")
    except:
        p("BG: transparent/theme")

    for shape in slide.shapes:
        li = shape.left  or 0
        ti = shape.top   or 0
        wi = shape.width or 0
        hi = shape.height or 0
        # convert EMU -> inches
        l = round(li/914400, 2)
        t = round(ti/914400, 2)
        w = round(wi/914400, 2)
        h = round(hi/914400, 2)
        p(f"\n  [{shape.shape_type}] '{shape.name}' pos=({l}\",{t}\") size={w}\"x{h}\"")

        # fill
        try:
            sf = shape.fill
            if sf.type:
                try:
                    p(f"    fill #{sf.fore_color.rgb}")
                except:
                    p(f"    fill type={sf.type}")
        except:
            pass

        # line
        try:
            line = shape.line
            if line.color and line.color.type:
                p(f"    line #{line.color.rgb} w={line.width}")
        except:
            pass

        # text content
        if shape.has_text_frame:
            tf = shape.text_frame
            for pi, para in enumerate(tf.paragraphs):
                full = para.text
                if not full.strip():
                    continue
                p(f"    Para[{pi}] align={para.alignment} spBefore={para.space_before} text='{full[:100]}'")
                for run in para.runs:
                    if not run.text.strip():
                        continue
                    fs = Pt(run.font.size).pt if run.font.size else None
                    bold = run.font.bold
                    italic = run.font.italic
                    fname = run.font.name
                    try:
                        if run.font.color.type:
                            col = f"#{run.font.color.rgb}"
                        else:
                            col = "theme"
                    except:
                        col = "?"
                    p(f"      run '{run.text[:60]}' size={fs}pt bold={bold} italic={italic} font={fname} color={col}")

# Slide master colors
p("\n\n=== SLIDE MASTER THEME XML ===")
master = prs.slide_master
clr = master._element.find('.//' + qn('a:clrScheme'))
if clr is not None:
    p(etree.tostring(clr, pretty_print=True).decode())
else:
    p("No clrScheme in master.")

# Try theme1.xml directly
p("\n=== THEME ELEMENT SEARCH ===")
for elem in master._element.iter():
    if 'clr' in elem.tag.lower() or 'color' in elem.tag.lower():
        if elem.text or len(list(elem)):
            p(f"  {elem.tag}: {etree.tostring(elem, pretty_print=True).decode()[:300]}")
            break

font_elem = master._element.find('.//' + qn('a:fontScheme'))
if font_elem is not None:
    p("\n=== FONT SCHEME ===")
    p(etree.tostring(font_elem, pretty_print=True).decode())

result = out.getvalue()
with open("inspect_out.txt", "w", encoding="utf-8") as f:
    f.write(result)
print("Done. See inspect_out.txt")
print(result[:5000])
