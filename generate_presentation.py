"""
generate_presentation_v4.py
============================
CORRECT approach: matches PRESENTATION1 FORMAT.pptx exactly.

FORMAT style (from screenshot analysis):
  - Slide background: LIGHT CREAM (#F5EDD5 / parchment) - NOT dark
  - Header bar: Dark maroon (#5B1F1F) full-width at top
  - Footer bar: Dark maroon (#632523) full-width at bottom
  - Corner triangle: Dark maroon top-right decoration
  - Slide title: Large, BLACK/dark bold text directly on cream body
  - Body text: DARK (black or dark maroon) on cream background
  - Gold (#CA9749): used for accents, header text, logo area only
"""

import os
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE   = os.path.dirname(os.path.abspath(__file__))
FORMAT = os.path.join(BASE, "PRESENTATION1 FORMAT.pptx")
LOGO   = os.path.join(BASE, "gm_university_logo.png")

def img(rel):
    p = os.path.join(BASE, rel)
    return p if os.path.exists(p) else None

# ─── EXACT COLOURS from format ────────────────────────────────────────────────
MAROON    = RGBColor(0x5B, 0x1F, 0x1F)   # header background
MAROON2   = RGBColor(0x63, 0x25, 0x23)   # footer / decorative
GOLD      = RGBColor(0xCA, 0x97, 0x49)   # header text / accent
CREAM     = RGBColor(0xF5, 0xED, 0xD5)   # slide body background (parchment)
DARK_TXT  = RGBColor(0x1A, 0x0A, 0x0A)   # main body text (near black)
MAROON_TXT= RGBColor(0x5B, 0x1F, 0x1F)   # headings / titles (dark maroon)
MID_TXT   = RGBColor(0x3C, 0x1A, 0x1A)   # secondary text
DIVIDER   = RGBColor(0x8B, 0x4F, 0x4F)   # internal divider lines
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
W, H      = 13.333, 7.5

# ─── Strip old slides, keep master ───────────────────────────────────────────
def open_prs():
    prs = Presentation(FORMAT)
    sldIdLst = prs.slides._sldIdLst
    rIds = [s.get(qn('r:id')) for s in list(sldIdLst)]
    for s in list(sldIdLst):
        sldIdLst.remove(s)
    for rId in rIds:
        try:
            prs.part.drop_rel(rId)
        except Exception:
            pass
    return prs

# ─── Helpers ──────────────────────────────────────────────────────────────────
def set_bg(slide, color=CREAM):
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = color

def blank(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(sl)
    return sl

def rect(slide, l, t, w, h, color):
    sh = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    return sh

def add_pic(slide, path, l, t, w, h=None):
    if not path or not os.path.exists(path): return
    try:
        if h: slide.shapes.add_picture(path, Inches(l), Inches(t), Inches(w), Inches(h))
        else: slide.shapes.add_picture(path, Inches(l), Inches(t), Inches(w))
    except Exception as e:
        print(f"  [pic warn] {e}")

def tb(slide, text, l, t, w, h,
       size=14, bold=False, italic=False,
       color=DARK_TXT, font="Times New Roman",
       align=PP_ALIGN.LEFT, wrap=True):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = wrap
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run()
    r.text = text; r.font.size = Pt(size); r.font.bold = bold
    r.font.italic = italic; r.font.color.rgb = color; r.font.name = font
    return box

def mtb(slide, lines, l, t, w, h,
        size=13.5, color=DARK_TXT, font="Times New Roman",
        bold=False, bullet=False, sp=22, indent=0.0):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True
    for i, line in enumerate(lines):
        pa = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        pa.space_before = Pt(2)
        if sp: pa.line_spacing = Pt(sp)
        r = pa.add_run()
        prefix = "\u25cf  " if bullet else ""
        r.text = prefix + line
        r.font.size = Pt(size); r.font.bold = bold
        r.font.color.rgb = color; r.font.name = font
    return box

# ─── CHROME: header/footer/logo on every slide ───────────────────────────────
#  Exactly matches the FORMAT layout:
#   • Full-width maroon top bar (1.22" tall)
#   • Right-triangle corner decoration (MAROON, top-right)
#   • Logo top-right
#   • Maroon bottom footer bar (0.62")
#   • "Date :" gold text in footer (content slides)
#   • Slide number gold text bottom-right (content slides)

def chrome(slide, slide_num=None, is_title=False):
    # Top header bar
    rect(slide, 0, 0, W, 1.22, MAROON)

    # Top-right corner right-triangle
    tri = slide.shapes.add_shape(5, Inches(10.75), Inches(0), Inches(2.6), Inches(2.5))
    tri.fill.solid(); tri.fill.fore_color.rgb = MAROON
    tri.line.fill.background()
    xfrm = tri._element.find('.//' + qn('a:xfrm'))
    if xfrm is None:
        xfrm = etree.SubElement(tri._element.find('.//' + qn('p:spPr')), qn('a:xfrm'))
    xfrm.set('flipH', '1')

    # Logo
    add_pic(slide, LOGO, 11.92, 0.02, 1.28, 1.18)

    # Bottom footer bar
    rect(slide, 0, 6.88, W, 0.62, MAROON2)

    if not is_title:
        tb(slide, "Date :", 0.38, 6.93, 1.8, 0.35,
           size=10, font="Bodoni MT", color=GOLD)
        if slide_num is not None:
            tb(slide, str(slide_num), 12.55, 6.91, 0.55, 0.35,
               size=11, bold=True, font="Arial", color=GOLD,
               align=PP_ALIGN.CENTER)

# ─── Section heading (like "Title of the Project" in the FORMAT) ──────────────
def slide_heading(slide, text):
    """Large Times New Roman heading, dark maroon, directly on cream background."""
    tb(slide, text,
       0.55, 1.28, 10.5, 0.88,
       size=32, bold=False, font="Times New Roman",
       color=MAROON_TXT, align=PP_ALIGN.LEFT)
    # Underline divider
    rect(slide, 0.55, 2.1, 12.3, 0.05, MAROON2)

# ─── Sub-heading ──────────────────────────────────────────────────────────────
def sub_heading(slide, text, y):
    tb(slide, text, 0.55, y, 12.3, 0.45,
       size=15, bold=True, font="Times New Roman",
       color=MAROON_TXT)

# Content area constants (below header + title line)
BODY_Y  = 2.2    # start of body content
BODY_L  = 0.55
BODY_W  = 12.3
BODY_H  = 4.55   # max height to footer

# ─── SLIDE 01 – TITLE ────────────────────────────────────────────────────────
def s01_title(prs):
    sl = blank(prs)
    chrome(sl, is_title=True)

    # University name in header
    tb(sl, "GM UNIVERSITY",
       3.7, 0.06, 6.5, 0.68,
       size=38, bold=True, font="Bodoni MT",
       color=GOLD, align=PP_ALIGN.CENTER)
    tb(sl, "Innovating Minds",
       4.6, 0.70, 4.5, 0.4,
       size=15, italic=True, font="Bodoni MT",
       color=GOLD, align=PP_ALIGN.CENTER)

    # Dept text (on cream)
    tb(sl, "Faculty of Computing and IT",
       0.5, 1.3, 12.33, 0.48,
       size=20, bold=True, font="Arial",
       color=MAROON_TXT, align=PP_ALIGN.CENTER)
    tb(sl, "School of Computer Applications",
       0.5, 1.76, 12.33, 0.42,
       size=18, bold=True, font="Arial",
       color=MAROON_TXT, align=PP_ALIGN.CENTER)

    rect(sl, 0.5, 2.25, 12.33, 0.05, MAROON2)

    tb(sl, "Project Presentation on",
       0.5, 2.35, 12.33, 0.45,
       size=16, font="Times New Roman",
       color=DARK_TXT, align=PP_ALIGN.CENTER)

    # Title box (maroon background)
    rect(sl, 0.5, 2.85, 12.33, 0.85, MAROON)
    tb(sl, '" VISION SAFESITE "',
       0.6, 2.87, 12.13, 0.55,
       size=30, bold=True, font="Arial",
       color=GOLD, align=PP_ALIGN.CENTER)
    tb(sl, "PPE Detection for Construction Site Safety using YOLOv8",
       0.6, 3.7, 12.13, 0.42,
       size=14, bold=True, font="Times New Roman",
       color=DARK_TXT, align=PP_ALIGN.CENTER)

    rect(sl, 0.5, 4.18, 12.33, 0.05, DIVIDER)

    # Course / Guide
    tb(sl, "Course :  VI Semester BCA          |          Batch No : ___________",
       0.5, 4.28, 12.33, 0.4,
       size=13.5, font="Times New Roman",
       color=MID_TXT, align=PP_ALIGN.CENTER)
    tb(sl, "Project Guide :  ________________________________________________",
       0.5, 4.72, 12.33, 0.4,
       size=13.5, font="Times New Roman",
       color=MID_TXT, align=PP_ALIGN.CENTER)

    rect(sl, 0.5, 5.17, 12.33, 0.05, DIVIDER)

    # Team members
    members = [
        "Team Members :",
        "   1.  Vinni                USN:  _______________________",
        "   2.  _______________   USN:  _______________________",
        "   3.  _______________   USN:  _______________________",
    ]
    mtb(sl, members, 0.6, 5.25, 12.0, 1.45,
        size=13, font="Times New Roman",
        color=DARK_TXT, sp=21)

    # Footer Date
    rect(sl, 0, 6.88, W, 0.62, MAROON2)
    tb(sl, "Date :", 0.38, 6.93, 1.8, 0.35,
       size=10, font="Bodoni MT", color=GOLD)

# ─── SLIDE 02 – TABLE OF CONTENTS ────────────────────────────────────────────
def s02_toc(prs):
    sl = blank(prs)
    chrome(sl, slide_num=1)

    # Slide title (like "Title of the Project" in the format)
    tb(sl, "Contents to be Covered :",
       0.55, 1.3, 11.0, 0.75,
       size=28, bold=False, font="Times New Roman",
       color=MAROON_TXT)
    rect(sl, 0.55, 2.05, 12.3, 0.05, MAROON2)

    toc = [
        "1.  Statement about the Problem",
        "2.  Objective and Scope of the Project",
        "3.  Literature Survey / Related Work",
        "4.  Hardware & Software Requirement",
        "5.  Existing System",
        "6.  Proposed System",
        "7.  System Architecture and Modules",
        "8.  Dataset & Detection Classes",
        "9.  Model Training & Results",
        "10. Output Demonstrations",
        "11. Conclusion",
        "12. References / Bibliography",
    ]
    for i, item in enumerate(toc):
        col = i // 6
        row = i % 6
        lx = 0.65 + col * 6.35
        ty = 2.18 + row * 0.75
        # Alternating row shading (like the FORMAT)
        if row % 2 == 0:
            rect(sl, lx - 0.1, ty - 0.04, 6.1, 0.68, RGBColor(0xEA, 0xDC, 0xC4))
        tb(sl, item, lx, ty + 0.06, 5.9, 0.55,
           size=14, font="Times New Roman", color=DARK_TXT)

# ─── Generic slide factory ────────────────────────────────────────────────────
def new_slide(prs, num, title_text):
    sl = blank(prs)
    chrome(sl, slide_num=num)
    slide_heading(sl, title_text)
    return sl

# ─── SLIDE 03 – PROBLEM STATEMENT ────────────────────────────────────────────
def s03_problem(prs):
    sl = new_slide(prs, 2, "1.  Statement about the Problem")

    # Stat boxes (maroon on cream)
    stats = [
        ("4,764",  "Worker deaths\n(USA, 2020)"),
        ("47.4%",  "Construction\nfatality share"),
        ("976",    "Construction\ndeaths alone"),
        ("0",      "Automated PPE\nmonitoring systems"),
    ]
    for i, (val, lbl) in enumerate(stats):
        lx = 0.55 + i * 3.2
        rect(sl, lx, BODY_Y, 3.0, 1.0, MAROON)
        rect(sl, lx, BODY_Y, 3.0, 0.07, GOLD)
        tb(sl, val, lx, BODY_Y + 0.04, 3.0, 0.55,
           size=26, bold=True, font="Arial",
           color=GOLD, align=PP_ALIGN.CENTER)
        tb(sl, lbl, lx, BODY_Y + 0.58, 3.0, 0.4,
           size=10, font="Times New Roman",
           color=WHITE, align=PP_ALIGN.CENTER)

    sub_heading(sl, "Problem Statement :", BODY_Y + 1.15)

    probs = [
        "Construction sites are among the most hazardous work environments globally.",
        "Absence / improper use of PPE (Hardhat, Safety Vest, Mask) is the leading cause of fatalities.",
        "Manual PPE monitoring is labour-intensive, subjective, and not scalable.",
        "Traditional CCTV provides NO automated detection or alerting for safety violations.",
        "A real-time intelligent automated PPE compliance detection system is critically needed.",
    ]
    mtb(sl, probs, BODY_L, BODY_Y + 1.65, BODY_W, 3.5,
        size=13.5, font="Times New Roman", color=DARK_TXT, bullet=True, sp=24)

    tb(sl, "Source: OSHA / U.S. Dept. of Labour, 2020",
       BODY_L, 6.6, BODY_W, 0.25,
       size=9, italic=True, font="Times New Roman",
       color=DIVIDER, align=PP_ALIGN.RIGHT)

# ─── SLIDE 04 – OBJECTIVE & SCOPE ────────────────────────────────────────────
def s04_objective(prs):
    sl = new_slide(prs, 3, "2.  Objective and Scope of the Project")

    sub_heading(sl, "Primary Objective :", BODY_Y)
    tb(sl,
       "To develop an automated real-time computer vision system using YOLOv8 that detects "
       "PPE compliance on construction sites — identifying Hardhats, Safety Vests, and Masks "
       "— and providing instant colour-coded visual feedback to reduce workplace injuries.",
       BODY_L, BODY_Y + 0.5, BODY_W, 0.88,
       size=13.5, font="Times New Roman", color=DARK_TXT)

    rect(sl, BODY_L, BODY_Y + 1.5, BODY_W, 0.05, DIVIDER)

    obj = [
        "Develop a custom YOLOv8 model trained on construction-site images",
        "Detect 10 safety-related object classes in real time",
        "Green bounding box = compliant; Red = PPE violation",
        "Support live webcam and pre-recorded video inference",
        "Provide a scalable, site-deployable monitoring solution",
    ]
    scope = [
        "Classes: Hardhat, Mask, NO-Hardhat, NO-Mask, NO-Safety Vest, Person, Safety Cone, Safety Vest, Machinery, Vehicle",
        "Dataset: 2,801 annotated images (Train 2605 / Val 114 / Test 82)",
        "Framework: Ultralytics YOLOv8 on PyTorch",
        "Platform: Windows / Linux, webcam or CCTV-ready",
    ]
    sub_heading(sl, "Specific Objectives :", BODY_Y + 1.65)
    mtb(sl, obj, BODY_L, BODY_Y + 2.12, 5.9, 3.5,
        size=13, font="Times New Roman", color=DARK_TXT, bullet=True, sp=22)

    rect(sl, 6.65, BODY_Y + 1.5, 0.05, 5.0, DIVIDER)

    sub_heading(sl, "Scope :", BODY_Y + 1.65)
    tb(sl, "Scope :", 6.8, BODY_Y + 1.65, 6.0, 0.42,
       size=15, bold=True, font="Times New Roman", color=MAROON_TXT)
    mtb(sl, scope, 6.8, BODY_Y + 2.12, 6.0, 3.5,
        size=13, font="Times New Roman", color=DARK_TXT, bullet=True, sp=23)

# ─── SLIDE 05 – LITERATURE SURVEY ────────────────────────────────────────────
def s05_literature(prs):
    sl = new_slide(prs, 4, "3.  Literature Survey / Related Work")
    papers = [
        ("2016", "YOLO – You Only Look Once  (Redmon et al., CVPR 2016)",
         "First single-stage real-time object detection model; pioneered detection as a regression problem."),
        ("2018", "YOLOv3: An Incremental Improvement  (Redmon & Farhadi)",
         "Multi-scale detection with Darknet-53 backbone; widely applied in early PPE research."),
        ("2020", "YOLOv4: Optimal Speed & Accuracy  (Bochkovskiy et al.)",
         "CSP backbone + Bag-of-Freebies training strategy; significant mAP improvement."),
        ("2023", "Ultralytics YOLOv8  (Jocher, Chaurasia & Qiu)",
         "Anchor-free head, best accuracy/speed trade-off. Selected for this project."),
        ("Gap",  "Research Gap Identified",
         "Prior PPE systems used YOLOv3/v4 or basic image processing, lacking robustness for dynamic sites."),
    ]
    for i, (yr, title, desc) in enumerate(papers):
        ty = BODY_Y + i * 0.94
        is_gap = (yr == "Gap")
        row_bg = RGBColor(0xEA, 0xDC, 0xC4) if i % 2 == 0 else CREAM
        if is_gap:
            row_bg = RGBColor(0xF0, 0xE0, 0xE0)
        rect(sl, BODY_L, ty, BODY_W, 0.88, row_bg)
        rect(sl, BODY_L, ty + 0.87, BODY_W, 0.02, DIVIDER)
        # Year badge
        rect(sl, BODY_L, ty, 0.85, 0.88, MAROON if not is_gap else MAROON2)
        tb(sl, yr, BODY_L, ty + 0.18, 0.87, 0.5,
           size=12, bold=True, font="Arial",
           color=GOLD, align=PP_ALIGN.CENTER)
        tb(sl, title, 1.5, ty + 0.05, 11.2, 0.38,
           size=13, bold=True, font="Times New Roman", color=MAROON_TXT)
        tb(sl, desc, 1.5, ty + 0.46, 11.2, 0.38,
           size=12, font="Times New Roman", color=MID_TXT)

# ─── SLIDE 06 – H/W & S/W ────────────────────────────────────────────────────
def s06_hwsw(prs):
    sl = new_slide(prs, 5, "4.  Hardware & Software Requirement")

    for col_i, (heading, items) in enumerate([
        ("Hardware", [
            "Training Platform:",
            "  Kaggle - NVIDIA Tesla P100 GPU (16 GB VRAM)",
            "  System RAM: 16 GB+",
            "",
            "Demo / Inference Machine:",
            "  Standard PC or Laptop with webcam",
            "  GPU optional (CPU inference supported)",
            "",
            "Future Deployment:",
            "  NVIDIA Jetson Nano",
            "  IP CCTV Camera with RTSP stream",
        ]),
        ("Software", [
            "Language   :  Python 3.10+",
            "Framework  :  PyTorch (deep learning backend)",
            "Model API  :  Ultralytics YOLOv8",
            "CV Library  :  OpenCV (capture + rendering)",
            "Visualisation : Matplotlib, Seaborn",
            "Data Handling : Pandas, NumPy",
            "IDE           :  VS Code / Kaggle Notebooks",
            "OS            :  Windows 10/11 | Linux Ubuntu",
            "Export        :  ONNX | TensorFlow Lite",
        ]),
    ]):
        lx = BODY_L + col_i * 6.4
        bg = RGBColor(0xF0, 0xE8, 0xD5) if col_i == 0 else RGBColor(0xEA, 0xDC, 0xC4)
        rect(sl, lx, BODY_Y, 6.1, 4.5, bg)
        rect(sl, lx, BODY_Y, 6.1, 0.48, MAROON)
        tb(sl, heading, lx + 0.15, BODY_Y + 0.07, 5.8, 0.4,
           size=17, bold=True, font="Arial", color=GOLD)
        mtb(sl, items, lx + 0.2, BODY_Y + 0.58, 5.75, 3.85,
            size=12.5, font="Times New Roman",
            color=DARK_TXT, bullet=False, sp=21)

# ─── SLIDE 07 – EXISTING SYSTEM ──────────────────────────────────────────────
def s07_existing(prs):
    sl = new_slide(prs, 6, "5.  Existing System")
    points = [
        ("1.  Manual Inspection",
         "Site supervisors visually verify PPE. Error-prone, unscalable, and impossible at night or on large sites."),
        ("2.  Passive CCTV Surveillance",
         "Records video with NO automated analysis — reviewed only after incidents occur."),
        ("3.  Image Processing / HOG+SVM",
         "Colour segmentation or hand-crafted features; poor accuracy in complex, variable-light conditions."),
        ("4.  Older YOLO Models (v3 / v4)",
         "Used in prior PPE research. Lower mAP and slower inference compared to modern YOLOv8."),
        ("5.  Drawbacks Summary",
         "High latency | Limited class diversity | No real-time feedback | Unsuitable for dynamic construction sites."),
    ]
    for i, (title, desc) in enumerate(points):
        ty = BODY_Y + i * 0.94
        bg = RGBColor(0xEA, 0xDC, 0xC4) if i % 2 == 0 else CREAM
        rect(sl, BODY_L, ty, BODY_W, 0.88, bg)
        rect(sl, BODY_L, ty + 0.87, BODY_W, 0.02, DIVIDER)
        tb(sl, title, BODY_L + 0.1, ty + 0.05, 12.0, 0.38,
           size=13.5, bold=True, font="Times New Roman", color=MAROON_TXT)
        tb(sl, desc, BODY_L + 0.3, ty + 0.47, 11.8, 0.38,
           size=12.5, font="Times New Roman", color=DARK_TXT)

# ─── SLIDE 08 – PROPOSED SYSTEM ──────────────────────────────────────────────
def s08_proposed(prs):
    sl = new_slide(prs, 7, "6.  Proposed System")
    steps = [
        ("1", "Input Acquisition",   "Live webcam or CCTV video ingested frame-by-frame via OpenCV."),
        ("2", "Pre-processing",      "Frames resized to 640x640 px; normalised to [0,1] range."),
        ("3", "YOLOv8 Inference",    "Custom model predicts bounding boxes, class IDs, and confidence scores."),
        ("4", "NMS Post-processing", "Non-Maximum Suppression removes duplicate detections (threshold 0.25)."),
        ("5", "Compliance Logic",    "Each Person checked: Hardhat/Mask/Vest present? Red=violation; Green=safe."),
        ("6", "Visual Output",       "Annotated frames displayed in real time with labels and compliance status."),
    ]
    for i, (n, title, desc) in enumerate(steps):
        col = i % 2; row = i // 2
        lx = BODY_L + col * 6.35
        ty = BODY_Y + row * 1.55
        bg = RGBColor(0xEA, 0xDC, 0xC4) if (row + col) % 2 == 0 else RGBColor(0xF0, 0xE8, 0xD5)
        rect(sl, lx, ty, 6.1, 1.45, bg)
        rect(sl, lx, ty, 0.65, 1.45, MAROON)
        tb(sl, n, lx, ty + 0.35, 0.65, 0.75,
           size=22, bold=True, font="Arial", color=GOLD, align=PP_ALIGN.CENTER)
        tb(sl, title, lx + 0.72, ty + 0.1, 5.2, 0.42,
           size=14, bold=True, font="Times New Roman", color=MAROON_TXT)
        tb(sl, desc, lx + 0.72, ty + 0.58, 5.2, 0.78,
           size=12.5, font="Times New Roman", color=DARK_TXT)

    rect(sl, BODY_L, BODY_Y + 4.75, BODY_W, 0.42, MAROON)
    tb(sl, "Why YOLOv8?   Real-time single-pass detection  |  Anchor-free head  |  Best mAP  |  ONNX/TFLite export ready",
       BODY_L + 0.15, BODY_Y + 4.82, BODY_W - 0.2, 0.35,
       size=11.5, font="Arial", color=GOLD)

# ─── SLIDE 09 – SYSTEM ARCHITECTURE ─────────────────────────────────────────
def s09_arch(prs):
    sl = new_slide(prs, 8, "7.  System Architecture and Modules")
    nodes = [
        ("Input\nSource",    0.45),
        ("Frame\nExtraction", 2.55),
        ("YOLOv8\nModel",    4.65),
        ("Compliance\nCheck", 6.75),
        ("Visual\nOutput",    8.85),
        ("Alert\nSystem",     10.75),
    ]
    for label, lx in nodes:
        rect(sl, lx, BODY_Y, 1.92, 1.35, MAROON)
        rect(sl, lx, BODY_Y, 1.92, 0.07, GOLD)
        tb(sl, label, lx, BODY_Y + 0.14, 1.92, 1.12,
           size=12, bold=True, font="Arial", color=WHITE, align=PP_ALIGN.CENTER)

    for ax in [2.37, 4.47, 6.57, 8.67, 10.57]:
        tb(sl, "->", ax, BODY_Y + 0.5, 0.3, 0.45,
           size=13, bold=True, font="Arial", color=MAROON_TXT, align=PP_ALIGN.CENTER)

    rect(sl, BODY_L, BODY_Y + 1.45, BODY_W, 0.04, DIVIDER)
    sub_heading(sl, "System Modules :", BODY_Y + 1.58)

    sub = [
        ("Data Layer",
         "2,801 annotated images  |  YOLOv8 label format  |  Train 2605 / Val 114 / Test 82"),
        ("Model Layer",
         "YOLOv8n backbone  |  CSP layers  |  Anchor-free detection head  |  NMS post-processor"),
        ("Application Layer",
         "OpenCV video capture  |  Real-time frame loop  |  Bounding-box renderer"),
        ("Output Layer",
         "Annotated video stream  |  Class & confidence labels  |  Compliance status overlay"),
    ]
    for i, (cat, detail) in enumerate(sub):
        col = i % 2; row = i // 2
        lx  = BODY_L + col * 6.35
        ty  = BODY_Y + 2.12 + row * 1.0
        bg  = RGBColor(0xEA, 0xDC, 0xC4) if (row+col) % 2 == 0 else RGBColor(0xF0, 0xE8, 0xD5)
        rect(sl, lx, ty, 6.1, 0.88, bg)
        rect(sl, lx, ty, 0.08, 0.88, MAROON)
        tb(sl, cat, lx + 0.18, ty + 0.05, 3.0, 0.38,
           size=13, bold=True, font="Times New Roman", color=MAROON_TXT)
        tb(sl, detail, lx + 0.18, ty + 0.46, 5.8, 0.38,
           size=11.5, font="Times New Roman", color=DARK_TXT)

# ─── SLIDE 10 – DATASET & CLASSES ────────────────────────────────────────────
def s10_dataset(prs):
    sl = new_slide(prs, 9, "8.  Dataset & Detection Classes")
    stats = [
        ("2,801", "Total Images"), ("2,605", "Training Set"),
        ("114",   "Validation Set"), ("82",  "Test Set"),
        ("10",    "Classes"),       ("100",  "Epochs"),
    ]
    for i, (v, l) in enumerate(stats):
        lx = 0.45 + i * 2.15
        rect(sl, lx, BODY_Y, 2.0, 1.0, MAROON)
        rect(sl, lx, BODY_Y, 2.0, 0.07, GOLD)
        tb(sl, v, lx, BODY_Y + 0.08, 2.0, 0.58,
           size=23, bold=True, font="Arial", color=GOLD, align=PP_ALIGN.CENTER)
        tb(sl, l, lx, BODY_Y + 0.65, 2.0, 0.3,
           size=10, font="Times New Roman", color=WHITE, align=PP_ALIGN.CENTER)

    sub_heading(sl, "10 Detection Classes  (Roboflow Universe Dataset) :", BODY_Y + 1.1)

    classes = [
        ("Hardhat",        "Worker wearing safety helmet",          MAROON),
        ("Mask",           "Worker wearing face mask",              MAROON),
        ("Safety Vest",    "Worker wearing hi-vis vest",            MAROON),
        ("NO-Hardhat",     "Helmet missing — VIOLATION",            MAROON2),
        ("NO-Mask",        "Mask missing — VIOLATION",              MAROON2),
        ("NO-Safety Vest", "Vest missing — VIOLATION",              MAROON2),
        ("Person",         "Generic person anchor class",           RGBColor(0x4A,0x6A,0x8A)),
        ("Safety Cone",    "Traffic / safety cone on site",         RGBColor(0x7A,0x50,0x10)),
        ("Machinery",      "Heavy construction equipment",          RGBColor(0x3A,0x5A,0x3A)),
        ("Vehicle",        "Trucks and site vehicles",              RGBColor(0x3A,0x5A,0x3A)),
    ]
    for i, (cls, desc, col) in enumerate(classes):
        c = i % 2; r = i // 2
        lx = BODY_L + c * 6.35
        ty = BODY_Y + 1.62 + r * 0.68
        bg = RGBColor(0xEA, 0xDC, 0xC4) if c == 0 else RGBColor(0xF0, 0xE8, 0xD5)
        rect(sl, lx, ty, 6.1, 0.62, bg)
        rect(sl, lx, ty, 0.08, 0.62, col)
        tb(sl, cls, lx + 0.18, ty + 0.08, 2.3, 0.42,
           size=12.5, bold=True, font="Times New Roman", color=MAROON_TXT)
        tb(sl, desc, lx + 2.55, ty + 0.1, 3.45, 0.38,
           size=12, font="Times New Roman", color=DARK_TXT)

    lbl = img("results/labels.jpg")
    add_pic(sl, lbl, 10.55, BODY_Y + 1.08, 2.55, 4.15)

# ─── SLIDE 11 – MODEL TRAINING ───────────────────────────────────────────────
def s11_training(prs):
    sl = new_slide(prs, 10, "9.  Model Training")
    config = [
        ("Base Model",      "YOLOv8n (nano) pre-trained on COCO128"),
        ("Epochs",          "100"),
        ("Training Time",   "2.719 hours on Kaggle (NVIDIA P100 GPU)"),
        ("Image Size",      "640 x 640 px"),
        ("Batch Size",      "16"),
        ("Optimiser",       "SGD with momentum, Auto learning-rate"),
        ("Loss Functions",  "Box loss + Classification + DFL"),
        ("Platform",        "Kaggle Notebook — Python 3 / Ultralytics 8.x"),
    ]
    sub_heading(sl, "Training Configuration :", BODY_Y)
    for i, (k, v) in enumerate(config):
        ty = BODY_Y + 0.5 + i * 0.6
        bg = RGBColor(0xEA, 0xDC, 0xC4) if i % 2 == 0 else CREAM
        rect(sl, BODY_L, ty, 6.3, 0.54, bg)
        rect(sl, BODY_L, ty, 2.5, 0.54, RGBColor(0xE0, 0xD0, 0xB5))
        tb(sl, k, BODY_L + 0.1, ty + 0.08, 2.3, 0.38,
           size=12, bold=True, font="Times New Roman", color=MAROON_TXT)
        tb(sl, v, BODY_L + 2.6, ty + 0.08, 3.6, 0.38,
           size=12, font="Times New Roman", color=DARK_TXT)

    tb_img = img("results/train_batch14672.jpg")
    add_pic(sl, tb_img, 7.15, BODY_Y, 5.9, 5.4)
    tb(sl, "Sample Training Batch (Final Epoch)",
       7.15, BODY_Y + 5.42, 5.9, 0.25,
       size=9.5, italic=True, font="Times New Roman",
       color=DIVIDER, align=PP_ALIGN.CENTER)

# ─── SLIDE 12 – RESULTS ──────────────────────────────────────────────────────
def s12_results(prs):
    sl = new_slide(prs, 11, "9.  Results & Performance Metrics")
    metrics = [
        ("mAP@50",    "~0.55", "Mean Avg. Precision\n(IoU = 0.50)"),
        ("mAP@50:95", "~0.35", "Across multiple\nIoU thresholds"),
        ("Precision",  "~0.63", "True-positive\ndetection rate"),
        ("Recall",     "~0.52", "Coverage of actual\nPPE violations"),
    ]
    for i, (m, v, d) in enumerate(metrics):
        lx = 0.45 + i * 3.22
        rect(sl, lx, BODY_Y, 3.05, 1.15, MAROON)
        rect(sl, lx, BODY_Y, 3.05, 0.07, GOLD)
        tb(sl, m, lx, BODY_Y + 0.05, 3.05, 0.42,
           size=14, bold=True, font="Arial", color=GOLD, align=PP_ALIGN.CENTER)
        tb(sl, v, lx, BODY_Y + 0.45, 3.05, 0.48,
           size=28, bold=True, font="Arial", color=WHITE, align=PP_ALIGN.CENTER)
        tb(sl, d, lx, BODY_Y + 0.9, 3.05, 0.22,
           size=9, font="Times New Roman", color=RGBColor(0xDD,0xCC,0xAA), align=PP_ALIGN.CENTER)

    cm = img("results/confusion_matrix.png")
    add_pic(sl, cm, 0.45, BODY_Y + 1.28, 5.1, 4.1)
    tb(sl, "Confusion Matrix",
       0.45, BODY_Y + 5.42, 5.1, 0.22,
       size=9.5, italic=True, font="Times New Roman",
       color=DIVIDER, align=PP_ALIGN.CENTER)

    rc = img("results/results.png")
    add_pic(sl, rc, 5.72, BODY_Y + 1.28, 7.38, 4.1)
    tb(sl, "Training Metrics — Loss down / mAP up over 100 Epochs",
       5.72, BODY_Y + 5.42, 7.38, 0.22,
       size=9.5, italic=True, font="Times New Roman",
       color=DIVIDER, align=PP_ALIGN.CENTER)

# ─── SLIDE 13 – OUTPUT DEMO ──────────────────────────────────────────────────
def s13_output(prs):
    sl = new_slide(prs, 12, "10. Output Demonstrations")
    tb(sl,
       "The trained YOLOv8 model annotates frames in real time. "
       "Green bounding box = PPE compliant  |  Red bounding box = Violation detected.",
       BODY_L, BODY_Y, BODY_W, 0.52,
       size=13.5, font="Times New Roman", color=DARK_TXT)

    vp = img("results/val_batch2_pred.jpg")
    add_pic(sl, vp, 0.5, BODY_Y + 0.62, 12.33, 4.65)
    tb(sl, "Validation Batch Predictions — YOLOv8n | 100 Epochs | Real-time inference",
       0.5, BODY_Y + 5.32, 12.33, 0.25,
       size=10, italic=True, font="Times New Roman",
       color=DIVIDER, align=PP_ALIGN.CENTER)

# ─── SLIDE 14 – CONCLUSION ───────────────────────────────────────────────────
def s14_conclusion(prs):
    sl = new_slide(prs, 13, "11. Conclusion")
    concl = [
        "Successfully demonstrated automated real-time PPE detection using a custom YOLOv8 model.",
        "Model trained for 100 epochs achieves practical detection across all 10 safety-related classes.",
        "Provides an immediate, scalable alternative to manual PPE compliance monitoring.",
        "Colour-coded bounding boxes (green = safe / red = violation) give intuitive instant feedback.",
        "Supports both pre-recorded video and live webcam inference with minimal hardware needs.",
    ]
    sub_heading(sl, "Conclusion :", BODY_Y)
    mtb(sl, concl, BODY_L, BODY_Y + 0.52, BODY_W, 2.4,
        size=14, font="Times New Roman", color=DARK_TXT, bullet=True, sp=24)

    rect(sl, BODY_L, BODY_Y + 3.08, BODY_W, 0.05, DIVIDER)

    future = [
        "Train for 200-300 epochs; compare YOLOv8 nano / small / medium / large variants.",
        "Implement worker ID tracking (ByteTrack/DeepSORT) with persistent violation log.",
        "Integrate automated alarm triggering (SMS/email) for safety management.",
        "Deploy on NVIDIA Jetson Nano for edge inference at construction sites.",
        "Extend to detect gloves, safety boots, and eye-protection gear.",
    ]
    sub_heading(sl, "Future Work :", BODY_Y + 3.2)
    mtb(sl, future, BODY_L, BODY_Y + 3.72, BODY_W, 2.2,
        size=13, font="Times New Roman", color=DARK_TXT, bullet=True, sp=22)

# ─── SLIDE 15 – REFERENCES ───────────────────────────────────────────────────
def s15_references(prs):
    sl = new_slide(prs, 14, "12. References / Bibliography")
    refs = [
        "Roboflow Universe (2022). Construction Site Safety Image Dataset. universe.roboflow.com",
        "Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLOv8. github.com/ultralytics",
        "Redmon, J., et al. (2016). You Only Look Once: Unified, Real-Time Object Detection. CVPR. arXiv:1506.02640",
        "Bochkovskiy, A., et al. (2020). YOLOv4: Optimal Speed and Accuracy of Detection. arXiv:2004.10934",
        "Redmon, J. & Farhadi, A. (2018). YOLOv3: An Incremental Improvement. arXiv:1804.02767",
        "U.S. Bureau of Labor Statistics / OSHA (2020). National Census of Fatal Occupational Injuries.",
        "Lin, T.-Y., et al. (2014). Microsoft COCO: Common Objects in Context. ECCV 2014.",
        "Terven, J. & Cordova-Esparza, D. (2023). A Comprehensive Review of YOLO. arXiv:2304.00501",
    ]
    for i, ref in enumerate(refs):
        ty = BODY_Y + i * 0.68
        bg = RGBColor(0xEA, 0xDC, 0xC4) if i % 2 == 0 else CREAM
        rect(sl, BODY_L, ty, BODY_W, 0.62, bg)
        rect(sl, BODY_L, ty + 0.61, BODY_W, 0.02, DIVIDER)
        tb(sl, f"[{i+1}]", BODY_L + 0.05, ty + 0.1, 0.52, 0.4,
           size=12, bold=True, font="Times New Roman", color=MAROON_TXT, align=PP_ALIGN.CENTER)
        tb(sl, ref, BODY_L + 0.62, ty + 0.1, 11.6, 0.45,
           size=11.5, font="Times New Roman", color=DARK_TXT)

# ─── SLIDE 16 – THANK YOU ────────────────────────────────────────────────────
def s16_thankyou(prs):
    sl = blank(prs)
    chrome(sl, is_title=True)

    # University name in header
    tb(sl, "GM UNIVERSITY", 3.7, 0.06, 6.5, 0.68,
       size=38, bold=True, font="Bodoni MT", color=GOLD, align=PP_ALIGN.CENTER)
    tb(sl, "Innovating Minds", 4.6, 0.70, 4.5, 0.4,
       size=15, italic=True, font="Bodoni MT", color=GOLD, align=PP_ALIGN.CENTER)

    # Maroon band (like the format thank-you slide)
    rect(sl, 0, 3.55, W, 1.05, MAROON2)
    tb(sl, "Thank you all",
       0.5, 3.52, 12.33, 1.05,
       size=60, bold=True, font="Cavolini",
       color=WHITE, align=PP_ALIGN.CENTER)

    tb(sl, "Questions & Discussion",
       2.5, 2.6, 8.5, 0.52,
       size=20, italic=True, font="Times New Roman",
       color=MAROON_TXT, align=PP_ALIGN.CENTER)

    tb(sl, "VISION SAFESITE  —  PPE Detection for Construction Site Safety using YOLOv8",
       1.5, 5.0, 10.5, 0.48,
       size=14, bold=True, font="Times New Roman", color=MAROON_TXT, align=PP_ALIGN.CENTER)
    tb(sl, "GM University, Davanagere  |  Faculty of Computing and IT  |  2025-26",
       1.5, 5.52, 10.5, 0.38,
       size=12, font="Times New Roman", color=MID_TXT, align=PP_ALIGN.CENTER)

    rect(sl, 0, 6.88, W, 0.62, MAROON2)
    tb(sl, "Date :", 0.38, 6.93, 1.8, 0.35,
       size=10, font="Bodoni MT", color=GOLD)

# ─── MAIN ─────────────────────────────────────────────────────────────────────
def main():
    print("Opening format template...")
    prs = open_prs()

    slides = [
        ("Title Slide",              s01_title),
        ("Table of Contents",        s02_toc),
        ("Problem Statement",        s03_problem),
        ("Objectives & Scope",       s04_objective),
        ("Literature Survey",        s05_literature),
        ("H/W & S/W Requirements",   s06_hwsw),
        ("Existing System",          s07_existing),
        ("Proposed System",          s08_proposed),
        ("System Architecture",      s09_arch),
        ("Dataset & Classes",        s10_dataset),
        ("Model Training",           s11_training),
        ("Results & Performance",    s12_results),
        ("Output Demonstrations",    s13_output),
        ("Conclusion & Future Work", s14_conclusion),
        ("References",               s15_references),
        ("Thank You",                s16_thankyou),
    ]

    print("Building slides...")
    for name, fn in slides:
        fn(prs)
        print(f"  OK  {name}")

    out = os.path.join(BASE, "VISION_SAFESITE_FINAL.pptx")
    prs.save(out)
    print(f"\nSaved -> {out}")
    print(f"Slides: {len(prs.slides)} | Size: {os.path.getsize(out)//1024} KB")

if __name__ == "__main__":
    main()
