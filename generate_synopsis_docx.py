from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def set_font(run, font_name='Times New Roman', font_size=12, bold=False, color=None):
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    # Force generic font mapping to avoid opening errors
    r = run._element
    r.rPr.rFonts.set(qn('w:ascii'), font_name)
    r.rPr.rFonts.set(qn('w:hAnsi'), font_name)
    r.rPr.rFonts.set(qn('w:eastAsia'), font_name)

def add_centered_para(doc, text, size=12, bold=False, space_after=12):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.5 # Set 1.5 Line Spacing
    run = p.add_run(text)
    set_font(run, font_size=size, bold=bold)
    return p

from docx.enum.text import WD_TAB_ALIGNMENT

def add_heading(doc, text, level=1):
    # Manual heading to control style perfectly
    p = doc.add_paragraph()
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    
    # Set Color to Blue for Main Headings (Level 1)
    color = RGBColor(0, 0, 255) if level == 1 else None
    set_font(run, font_size=14 if level==1 else 12, bold=True, color=color)
    return p

def add_body_text(doc, text, bold=False, bullet=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bullet:
        p.style = 'List Bullet'
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5 # Set 1.5 Line Spacing
    run = p.add_run(text)
    set_font(run, font_size=12, bold=bold)
    return p

def create_docx():
    doc = Document()
    
    # A4 Setup
    section = doc.sections[0]
    section.page_height = Inches(11.69)
    section.page_width = Inches(8.27)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    
    # Enable different first page header/footer (Default is empty, which is what we want)
    section.different_first_page_header_footer = True
    
    # --- HEADER & FOOTER (Outside Border Logic) ---
    # Header: Top Right -> VISION SAFESITE
    header = section.header
    p_header = header.paragraphs[0]
    p_header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run_h = p_header.add_run("VISION SAFESITE")
    set_font(run_h, font_size=10, bold=True)
    
    # Footer: Bottom Left -> GM UNIVERSITY... | Bottom Right -> Page No
    footer = section.footer
    p_footer = footer.paragraphs[0]
    p_footer.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    # Use tabs for split alignment
    tab_stops = p_footer.paragraph_format.tab_stops
    tab_stops.add_tab_stop(Inches(6.27), WD_TAB_ALIGNMENT.RIGHT) # Approx A4 text width
    
    run_foot_left = p_footer.add_run("GM UNIVERSITY DAVANGERE")
    set_font(run_foot_left, font_size=10, bold=True)
    
    run_tab = p_footer.add_run("\t")
    
    # Note: Adding dynamic page numbers in python-docx is complex, usually requires XML insertion.
    # For now, we will add a placeholder or simple text.
    # Actually, let's try to add the field code for page number.
    run_page = p_footer.add_run("Page ")
    set_font(run_page, font_size=10, bold=True)
    
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    p_footer._p.addnext(fldChar1)
    
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = "PAGE"
    fldChar1.addnext(instrText)
    
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')
    instrText.addnext(fldChar2)

    # --- TITLE PAGE ---
    try:
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_logo = p_logo.add_run()
        run_logo.add_picture('Picture1.jpg', width=Inches(6.0))
        p_logo.paragraph_format.space_after = Pt(12)
    except:
        print("Picture1.jpg not found, skipping logo")

    add_centered_para(doc, "Project Report on", size=14, bold=True, space_after=24)
    add_centered_para(doc, "“VISION SAFESITE”", size=24, bold=True, space_after=24)
    add_centered_para(doc, "Submitted for the partial fulfilment of the requirement for the completion of the Degree", size=14, bold=True, space_after=12)

    # Highlighted BCA Paragraph
    p_bca = doc.add_paragraph()
    p_bca.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_bca.paragraph_format.space_before = Pt(12)
    p_bca.paragraph_format.space_after = Pt(24)
    
    # Text run with color
    run_bca = p_bca.add_run("Bachelor of Computer Applications (BCA)")
    set_font(run_bca, font_size=16, bold=True, color=RGBColor(0x8B, 0x00, 0x00)) # Dark Red
    
    # Shading (Background Color)
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'D8A0D8') # Light Purple
    p_bca._p.get_or_add_pPr().append(shd)
    
    add_centered_para(doc, "Project Guide", size=14, bold=True)
    add_centered_para(doc, "Teja H (MCA)", size=12, bold=False, space_after=6)
    add_centered_para(doc, "Assistant Professor", size=12, bold=False, space_after=48)
    
    add_centered_para(doc, "(Academic Year 2025-26)", size=14, bold=True, space_after=48)
    
    add_centered_para(doc, "Submitted By", size=14, bold=True, space_after=12)
    
    add_centered_para(doc, "Submitted By", size=14, bold=True, space_after=12)
    
    # Student Table
    add_centered_para(doc, "Table 1: Project Team Members", size=10, bold=True, space_after=6)
    table = doc.add_table(rows=3, cols=3)
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    students = [
        ("1.", "Sushma M V", "U23C01CA061"),
        ("2.", "Vinaya S B", "U23C01CA069"),
        ("3.", "Vinayak M B", "U23C01CA070")
    ]
    for i, row_data in enumerate(students):
        cells = table.rows[i].cells
        for j, txt in enumerate(row_data):
            p = cells[j].paragraphs[0]
            run = p.add_run(txt)
            set_font(run, bold=True)
            
    # Signatures
    doc.add_paragraph().paragraph_format.space_before = Pt(48)
    sig_table = doc.add_table(rows=4, cols=3)
    sig_table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    sigs_row1 = ["________________", "________________", "________________"]
    sigs_row2 = ["HOD", "Project Guide", "Dean"]
    sigs_row3 = ["Mrs. Usha N", "Teja H (MCA)", "Dr. Shwetha S Marigoudar"]
    sigs_row4 = ["MCA, KSET", "Assistant Professor", "B.E, M.Tech (Ph.D)"]
    
    all_rows = [sigs_row1, sigs_row2, sigs_row3, sigs_row4]
    
    for r_idx, row_data in enumerate(all_rows):
        for c_idx, text in enumerate(row_data):
            p = sig_table.rows[r_idx].cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(text)
            set_font(run, bold=True, font_size=10 if r_idx > 1 else 12)

    doc.add_paragraph().paragraph_format.space_before = Pt(36)
    add_centered_para(doc, "SCHOOL OF COMPUTER APPLICATIONS", size=14, bold=True, space_after=6)
    add_centered_para(doc, "FACULTY OF COMPUTING & IT", size=14, bold=True, space_after=6)
    add_centered_para(doc, "GM UNIVERSITY, Davangere- 577006", size=14, bold=True)
    
    doc.add_page_break()

    # --- INDEX ---
    add_centered_para(doc, "INDEX", size=16, bold=True, space_after=24)
    
    # Create Table with Borders ('Table Grid' ensures all borders are shown)
    table = doc.add_table(rows=1, cols=3)
    table.style = 'Table Grid'
    
    # Set Column Widths (Approximation)
    # Note: python-docx column width setting can be finicky, explicit cell width is often safer, 
    # but we will try setting column widths first.
    table.autofit = False
    table.allow_autofit = False
    
    try:
        table.columns[0].width = Inches(0.8)
        table.columns[1].width = Inches(4.47)
        table.columns[2].width = Inches(1.0)
    except Exception as e:
        print(f"Warning setting table width: {e}")
    
    # Header Row
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Sl. No.'
    hdr_cells[1].text = 'Particulars'
    hdr_cells[2].text = 'Page No.'
    
    # Style Header
    for cell in hdr_cells:
        # Center align header text
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        # Make bold
        if p.runs:
            set_font(p.runs[0], bold=True)
        else:
            # safety if text didn't create a run (unlikely)
            run = p.add_run()
            set_font(run, bold=True)

    index_items = [
        "1. Introduction",
        "2. Problem Statement",
        "3. Objective and scope of the project",
        "4. Literature Survey/Related Work",
        "5. Proposed System",
        "6. System Architecture",
        "7. Hardware & Software to be used",
        "8. Conclusion",
        "9. References/Bibliography"
    ]
    
    for item in index_items:
        # Split "1. Introduction" into "1" and "Introduction"
        parts = item.split('. ', 1)
        if len(parts) == 2:
            sl_no, content = parts
        else:
            sl_no, content = "", item
            
        row_cells = table.add_row().cells
        
        # Col 1: Sl. No.
        row_cells[0].text = sl_no
        row_cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if row_cells[0].paragraphs[0].runs:
            set_font(row_cells[0].paragraphs[0].runs[0], font_size=12)
            
        # Col 2: Particulars
        row_cells[1].text = content
        if row_cells[1].paragraphs[0].runs:
            set_font(row_cells[1].paragraphs[0].runs[0], font_size=12)
            
        # Col 3: Page No (Leave empty for now as dynamic numbering is complex)
        row_cells[2].text = ""  
        if row_cells[2].paragraphs[0].runs:
            set_font(row_cells[2].paragraphs[0].runs[0], font_size=12)
        
    doc.add_page_break()

    # --- CONTENT ---
    
    # 1. Introduction
    add_heading(doc, "1. Introduction")
    add_body_text(doc, "VISION SAFESITE: AI-Powered PPE Detection System.", bold=True)
    add_body_text(doc, "The construction industry is a cornerstone of global infrastructure but suffers from one of the highest rates of occupational hazards. 'Vision Safesite' focuses on leveraging advanced Computer Vision to automatically detect Personal Protective Equipment (PPE) compliance in real-time. By utilizing the YOLOv8 architecture, this system serves as an automated, always-on 'Digital Safety Supervisor'. It identifies workers and checks for mandatory gear (Hardhats, Vests, Masks), flagging violations instantly. This shifts safety management from reactive post-incident analysis to proactive real-time prevention.")

    # 2. Problem Statement
    add_heading(doc, "2. Problem Statement")
    add_body_text(doc, "Construction sites are hazardous environments characterized by moving machinery and precarious heights. The primary cause of severe injury is often the simple failure to wear appropriate PPE. While regulations like proper hardhat usage reduce brain injury risk by 80%, compliance on the ground is inconsistent.")
    add_body_text(doc, "Current Limitations:", bold=True)
    add_body_text(doc, "• Manual Supervision: Safety officers cannot physically monitor large sites 24/7. Supervision leads to the 'Hawthorne Effect' where workers only comply when watched.", bullet=False)
    add_body_text(doc, "• Passive Monitoring: Traditional CCTV is recorded passively and only reviewed after an accident occurs ('Forensics'), failing to prevent the incident.", bullet=False)
    add_body_text(doc, "• Statistical Impact: Head injuries account for 20% of fatalities. There is a critical unmet need for a system that bridges the gap between safety policy and on-site reality.", bullet=True)

    # 3. Objectives
    doc.add_page_break()
    add_heading(doc, "3. Objective and scope of the project")
    add_body_text(doc, "Objectives:", bold=True)
    objectives = [
        "Design a robust PPE detection system using YOLOv8.",
        "Curate a diverse dataset of construction imagery covering various angles and lighting.",
        "Detect 10 distinct classes: Hardhat, Mask, No-Hardhat, No-Mask, No-Vest, Person, Cone, Vest, Machinery, Vehicle.",
        "Achieve a Mean Average Precision (mAP@50) > 0.85 for reliable alerts.",
        "Optimize inference to run on standard hardware (non-industrial servers)."
    ]
    for obj in objectives:
        add_body_text(doc, obj, bullet=True)
        
    add_body_text(doc, "Scope:", bold=True)
    add_body_text(doc, "The system is designed for active construction sites using standard CCTV feeds. It focuses on visual detection of PPE and specific violations. Out of scope items include biometric facial recognition (identity tracking) and night-vision thermal analysis.")

    # 4. Literature Survey
    doc.add_page_break()
    add_heading(doc, "4. Literature Survey/Related Work")
    add_body_text(doc, "[1] Redmon et al. (2016) - YOLO: Revolutionized object detection by treating it as a single regression problem, enabling real-time speeds (45 FPS) compared to previous slow region-based methods.")
    add_body_text(doc, "[2] Ren et al. (2015) - Faster R-CNN: Proposed Region Proposal Networks. While highly accurate, the two-stage process (7 FPS) is too slow for live safety intervention.")
    add_body_text(doc, "[3] Ultralytics (2023) - YOLOv8: The current State-of-the-Art. It uses 'anchor-free' detection which generalizes better to diverse object shapes (like vests/helmets) and offers the best speed-accuracy trade-off.")
    add_body_text(doc, "[4] Roboflow Universe: Provided the 'Construction Site Safety' dataset, containing 600+ original images augmented to 1500+ for robust model training.")

    # 5. Proposed System
    add_heading(doc, "5. Proposed System")
    add_body_text(doc, "Vision Safesite is an automated surveillance solution acting as a digital safety officer.")
    add_body_text(doc, "Key Features:", bold=True)
    add_body_text(doc, "• Real-time Processing: Processes video at 30+ frames per second.", bullet=False)
    add_body_text(doc, "• Multi-Class Awareness: Distinguishes between Machinery, Workers, and PPE.", bullet=False)
    add_body_text(doc, "• Violation Logic: Automatically triggers an alert if a 'Person' is detected without a corresponding 'Hardhat' or 'Vest'.", bullet=False)
    
    add_body_text(doc, "Methodology:", bold=True)
    add_body_text(doc, "1. Training: The model is trained on annotated data for 100 epochs using the SGD optimizer, minimizing Box and Class loss.", bullet=False)
    add_body_text(doc, "2. Inference: Live frames are captured, resized to 640x640, and passed through the neural network.", bullet=False)
    add_body_text(doc, "3. Visualization: Bounding boxes are drawn—Green for Safe, Red for Unsafe—providing immediate visual feedback.", bullet=False)

    # 6. Architecture
    add_heading(doc, "6. System Architecture")
    add_body_text(doc, "The system follows a high-efficiency linear pipeline:")
    steps = [
        "1. Input Layer: Capture raw video via OpenCV.",
        "2. Preprocessing: Resize to 640x640, Normalize pixel values (0-1).",
        "3. Model Layer (YOLOv8): Backbone (CSPDarknet) extracts features -> Neck (PANet) fuses scales -> Head predicts boxes.",
        "4. Post-Processing: Non-Maximum Suppression (NMS) filters duplicate boxes.",
        "5. Application Layer: Safety logic applies rules (e.g., No Hat = Alert) and overlays graphics."
    ]
    for s in steps:
        add_body_text(doc, s, bullet=False)
    # Data Flow Image
    import os
    if os.path.exists("data_flow.png"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture("data_flow.png", width=Inches(6.0))
        p.paragraph_format.space_after = Pt(6)
        add_centered_para(doc, "Fig 1: System Data Flow Diagram", size=10, bold=True, space_after=12)
    else:
        add_body_text(doc, "Data Flow: Camera Sensor -> Frame Buffer -> GPU Inference -> Alert Logic -> Display Monitor.")

    # 7. HW/SW Tables
    # doc.add_page_break() # Removed PageBreak as per user request (continuous flow from sec 6)
    add_heading(doc, "7. Hardware & Software to be used")
    add_body_text(doc, "To ensure smooth operation, the following hardware and software configurations are required. The system is designed to be lightweight but benefits from GPU acceleration.")
    
    doc.add_heading('7.1 Hardware Requirements', level=3)
    add_centered_para(doc, "Table 2: Hardware Requirements", size=10, bold=True, space_after=6)
    
    hw_table = doc.add_table(rows=1, cols=3)
    hw_table.style = 'Table Grid'
    hdr_cells = hw_table.rows[0].cells
    hdr_cells[0].text = 'Component'
    hdr_cells[1].text = 'Minimum Requirement'
    hdr_cells[2].text = 'Recommended Specification'
    
    hw_data = [
        ["Processor", "Intel Core i5 (8th Gen)", "Intel Core i7 / AMD Ryzen 7"],
        ["RAM", "8 GB DDR4", "16 GB DDR4 or higher"],
        ["GPU", "NVIDIA GTX 1050 (4GB)", "NVIDIA RTX 3060 (12GB)"],
        ["Camera", "720p USB Webcam", "1080p IP Camera with RTSP Support"],
        ["Storage", "256 GB SSD", "1 TB NVMe SSD for Dataset & Logs"]
    ]
    for row in hw_data:
        cells = hw_table.add_row().cells
        cells[0].text = row[0]
        cells[1].text = row[1]
        cells[2].text = row[2]
        
    doc.add_heading('7.2 Software Requirements', level=3)
    add_centered_para(doc, "Table 3: Software Requirements", size=10, bold=True, space_after=6)
    
    sw_table = doc.add_table(rows=1, cols=2)
    sw_table.style = 'Table Grid'
    hdr_cells = sw_table.rows[0].cells
    hdr_cells[0].text = 'Component'
    hdr_cells[1].text = 'Specification and Version'
    
    sw_data = [
        ["Operating System", "Windows 10/11 or Linux Ubuntu 20.04 LTS"],
        ["Programming Language", "Python 3.9+ (Type-safe and modern features)"],
        ["Deep Learning Framework", "PyTorch 2.0 (with CUDA support)"],
        ["YOLO Library", "Ultralytics YOLOv8"],
        ["Image Processing", "OpenCV (cv2) 4.8+"],
        ["IDE/Editor", "VS Code, PyCharm, or Jupyter Notebooks"]
    ]
    for row in sw_data:
        cells = sw_table.add_row().cells
        cells[0].text = row[0]
        cells[1].text = row[1]

    # 8. Conclusion
    add_heading(doc, "8. Conclusion")
    add_body_text(doc, "'Vision Safesite' successfully demonstrates the feasibility of AI-driven safety monitoring. By automating compliance checks, it reduces reliance on manual patrols and provides constant coverage. The system achieves high accuracy and real-time performance on standard hardware, making advanced safety technology accessible.")
    add_body_text(doc, "Future Scope:", bold=True)
    add_body_text(doc, "Future iterations will include Cloud Integration for centralized data dashboards and Action Recognition to detect unsafe behaviors like running.")

    # 9. References
    add_heading(doc, "9. References/Bibliography")
    add_body_text(doc, "1. Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLOv8. GitHub repository.")
    add_body_text(doc, "2. Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You Only Look Once: Unified, Real-Time Object Detection. CVPR.")
    add_body_text(doc, "3. Bochkovskiy, A., Wang, C. Y., & Liao, H. Y. M. (2020). YOLOv4: Optimal Speed and Accuracy of Object Detection. arXiv.")
    add_body_text(doc, "4. Roboflow Universe. (2024). Construction Site Safety Dataset.")
    add_body_text(doc, "5. OSHA. (2023). 'Worker Safety Statistics'. Occupational Safety and Health Administration.")

    doc.save('Project_Synopsis.docx')
    print("Word document generated: Project_Synopsis.docx")

if __name__ == "__main__":
    create_docx()
