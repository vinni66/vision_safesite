from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Frame, PageTemplate, Image
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.utils import ImageReader
import os

def draw_border(canvas, doc):
    canvas.saveState()
    # 1. Draw Border
    canvas.setStrokeColor(colors.black)
    canvas.setLineWidth(1)
    width, height = A4
    margin = 40 
    canvas.rect(margin, margin, width - 2*margin, height - 2*margin)
    
    # 2. Header/Footer (Outside Border)
    # Only draw on pages with content (page number > 1) because Page 1 is Title Page
    page_num = canvas.getPageNumber()
    
    if page_num > 1:
        canvas.setFont("Times-Bold", 10)
        canvas.setFillColor(colors.black)
        
        # Header: Top Right -> VISION SAFESITE
        # Position: Slightly above the top margin of the border (height - margin)
        canvas.drawRightString(width - margin, height - margin + 10, "VISION SAFESITE")
        
        # Footer: Bottom Left -> GM UNIVERSITY DAVANGERE
        # Position: Slightly below the bottom margin (margin)
        canvas.drawString(margin, margin - 20, "GM UNIVERSITY DAVANGERE")
        
        # Footer: Bottom Right -> Page No
        canvas.drawRightString(width - margin, margin - 20, f"Page {page_num}")
    
    canvas.restoreState()

def create_synopsis():
    filename = "Project_Synopsis.pdf"
    doc = SimpleDocTemplate(filename, pagesize=A4,
                            rightMargin=55, leftMargin=55,
                            topMargin=55, bottomMargin=55)
    
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='normal')
    template = PageTemplate(id='border_page', frames=frame, onPage=draw_border)
    doc.addPageTemplates([template])
    
    styles = getSampleStyleSheet()
    style_normal = styles['Normal']
    
    # Continuous Flow Styling - compacted to fit content
    # UPDATED: Body Text -> Times New Roman, Size 12, 1.5 Line Spacing (Leading 18)
    style_justify = ParagraphStyle(name='Justify', parent=style_normal, alignment=TA_JUSTIFY, spaceAfter=10, fontSize=12, leading=18, fontName='Times-Roman', textColor=colors.black)
    style_center = ParagraphStyle(name='Center', parent=style_normal, alignment=TA_CENTER, spaceAfter=4, fontSize=12, leading=14, fontName='Times-Roman', textColor=colors.black)
    style_center_bold = ParagraphStyle(name='CenterBold', parent=style_center, fontName='Times-Bold')
    
    # UPDATED: Heading -> Times New Roman, Size 14, Bold. Keeping Blue as per previous customization, or Black if preferred.
    # User requested: "heading 14 with Bold"
    style_heading = ParagraphStyle(name='Heading', parent=style_normal, alignment=TA_CENTER, fontSize=14, leading=18, spaceAfter=12, fontName='Times-Bold', textColor=colors.blue)
    
    style_sub_heading = ParagraphStyle(name='SubHeading', parent=style_normal, alignment=TA_LEFT, fontSize=12, leading=16, spaceAfter=10, fontName='Times-Bold', textColor=colors.black)
    style_bullet = ParagraphStyle(name='Bullet', parent=style_justify, bulletIndent=20, leftIndent=30, spaceAfter=8)
    
    # NEW: Capability for Table/Figure Captions
    style_caption = ParagraphStyle(name='Caption', parent=style_center, fontSize=10, fontName='Times-Bold', spaceAfter=6, spaceBefore=6)

    story = []
    
    # --- PAGE 1: TITLE PAGE ---
    story.append(Spacer(1, 10))
    try:
        # Calculate full width (A4 width - margins) = 595 - 110 = 485
        # Set to safely fit: 480
        target_width = 480
        img_check = ImageReader('Picture1.jpg')
        iw, ih = img_check.getSize()
        aspect = ih / float(iw)
        target_height = target_width * aspect
        
        logo = Image('Picture1.jpg', width=target_width, height=target_height)
        logo.hAlign = 'CENTER'
        story.append(logo)
        story.append(Spacer(1, 10))
    except:
        print("Picture1.jpg not found, skipping logo")
        story.append(Spacer(1, 30))
        
    story.append(Paragraph("Project Report on", style_center_bold))
    story.append(Paragraph("“VISION SAFESITE”", ParagraphStyle(name='Title', parent=style_center_bold, fontSize=18, leading=22, spaceAfter=10)))
    story.append(Paragraph("Submitted for the partial fulfilment of the requirement for the completion of the Degree of", style_center_bold))
    
    # BCA Highlight Style
    style_bca = ParagraphStyle(
        name='BCA_Highlight',
        parent=style_center_bold,
        fontSize=16,
        textColor=colors.HexColor("#8B0000"),  # Dark Red
        backColor=colors.HexColor("#D8A0D8"),  # Light Purple / Plum
        borderPadding=10,
        spaceBefore=10,
        spaceAfter=10
    )
    story.append(Paragraph("Bachelor of Computer Applications (BCA)", style_bca))
    story.append(Spacer(1, 30))
    story.append(Paragraph("Project Guide", style_center_bold))
    story.append(Paragraph("Teja H (MCA)", style_center))
    story.append(Paragraph("Assistant Professor", style_center))
    story.append(Spacer(1, 30))
    story.append(Paragraph("(Academic Year 2025-26)", style_center_bold))
    story.append(Spacer(1, 30))
    story.append(Paragraph("Submitted By", style_center_bold))
    story.append(Spacer(1, 10))
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("Table 1: Project Team Members", style_caption))
    
    students = [
        ["1.", "Sushma M V", "U23C01CA061"],
        ["2.", "Vinaya S B", "U23C01CA069"],
        ["3.", "Vinayak M B", "U23C01CA070"]
    ]
    t_students = Table(students, colWidths=[30, 200, 150])
    t_students.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), 'Times-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 12),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.black),
    ]))
    story.append(t_students)
    story.append(Spacer(1, 40))
    
    sig_data = [
        ["________________", "________________", "________________"],
        ["HOD", "Project Guide", "Dean"],
        ["Mrs. Usha N", "Teja H (MCA)", "Dr. Shwetha S Marigoudar"],
        ["MCA, KSET", "Assistant Professor", "B.E, M.Tech (Ph.D)"]
    ]
    t_sigs = Table(sig_data, colWidths=[150, 150, 180])
    t_sigs.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,-1), 'Times-Bold'),
        ('FONTSIZE', (0,2), (-1,-1), 10),
        ('TOPPADDING', (0,1), (-1,1), 5),
        ('TOPPADDING', (0,2), (-1,-1), 0)
    ]))
    story.append(t_sigs)
    story.append(Spacer(1, 20))
    story.append(Paragraph("SCHOOL OF COMPUTER APPLICATIONS", style_center_bold))
    ptext = '<font size=14><b>FACULTY OF COMPUTING & IT</b></font>'
    story.append(Paragraph(ptext, style_center_bold))
    story.append(Paragraph("GM UNIVERSITY", style_center_bold))
    story.append(Paragraph("Davangere- 577006", style_center_bold))
    story.append(PageBreak())

    # --- PAGE 2: INDEX ---
    story.append(Paragraph("Index", style_heading))
    
    # Table Data for Index
    index_data = [
        ["Sl. No.", "Particulars", "Page No."],
        ["1", "Introduction", "3"],
        ["2", "Problem Statement", "3"],
        ["3", "Objective and scope of the project", "4"],
        ["4", "Literature Survey/Related Work", "4"],
        ["5", "Proposed System", "5"],
        ["6", "System Architecture", "5"],
        ["7", "Hardware & Software to be used", "6"],
        ["8", "Conclusion", "7"],
        ["9", "References/Bibliography", "7"]
    ]
    
    t_index = Table(index_data, colWidths=[50, 350, 80])
    t_index.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.black),  # All borders
        ('FONTNAME', (0,0), (-1,0), 'Times-Bold'), # Header Bold
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),       # Center align mostly
        ('ALIGN', (1,1), (1,-1), 'LEFT'),          # Particulars Left Aligned
        ('FONTNAME', (0,1), (-1,-1), 'Times-Roman'),
        ('FONTSIZE', (0,0), (-1,-1), 12),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_index)
    story.append(PageBreak())
    
    # --- CONTINUOUS CONTENT ---
    
    def add_section(title, level=1):
        bookmark_name = f"REF_{title}"
        if level == 1:
            story.append(Paragraph(title + f'<a name="{bookmark_name}"/>', style_heading))
        else:
            story.append(Paragraph(title + f'<a name="{bookmark_name}"/>', style_sub_heading))

    # 1. Introduction
    add_section("1. Introduction")
    story.append(Paragraph("<b>VISION SAFESITE: AI-Powered PPE Detection System.</b>", style_justify))
    story.append(Paragraph("The construction industry is a major contributor to the global economy but unfortunately suffers from high accident rates. 'Vision Safesite' leverages cutting-edge Artificial Intelligence and Computer Vision to address this critical issue. The project's core mission is to automate the monitoring of Personal Protective Equipment (PPE) compliance in real-time.", style_justify))
    story.append(Paragraph("Using the YOLOv8 architecture, Vision Safesite functions as an indefatigable 'Digital Safety Supervisor'. It continuously scans video feeds to identify workers and verify the presence of mandatory safety gear: Hardhats, Safety Vests, and Face Masks. By flagging violations instantly, the system shifts the safety paradigm from reactive incident reporting to proactive risk prevention.", style_justify))

    # 2. Problem Statement
    add_section("2. Problem Statement")
    story.append(Paragraph("Construction sites are dynamic, hazardous environments filled with heavy machinery, uneven terrain, and opportunities for falls. The most common cause of severe injury and fatality is the failure to wear appropriate PPE.", style_justify))
    story.append(Paragraph("<b>Current Limitations Explained:</b>", style_sub_heading))
    story.append(Paragraph("• <b>Manual Supervision:</b> Human safety officers are limited by fatigue and field of view. They cannot monitor every corner of a sprawling site simultaneously. Furthermore, the 'Hawthorne Effect' suggests workers often only comply when they know they are being watched, leading to lapses when supervision is absent.", style_bullet))
    story.append(Paragraph("• <b>Passive Monitoring:</b> Traditional CCTV systems record footage for liability and post-accident investigation ('Forensics'). They do not provide real-time alerts to prevent the accident from happening in the first place.", style_bullet))
    story.append(Paragraph("• <b>Statistical Urgency:</b> Head injuries alone account for nearly 20% of construction fatalities. Consistent hardhat usage can reduce this risk drastically. There is an urgent need for a solution that enforces policy continuously and impartially.", style_bullet))

    # 3. Objectives and Scope
    story.append(PageBreak())
    add_section("3. Objective and scope of the project")
    story.append(Paragraph("<b>Objectives:</b>", style_sub_heading))
    objs = [
        "To design and deploy a high-accuracy object detection model using YOLOv8.",
        "To curate a robust dataset of construction imagery, annotated with precision for supervised learning.",
        "To detect and classify 10 distinct classes including: Hardhat, Mask, No-Hardhat, No-Mask, No-Vest, Person, Safety Cone, Safety Vest, Machinery, and Vehicle.",
        "To achieve a Mean Average Precision (mAP@50) of greater than 0.85, ensuring false positives are minimized.",
        "To optimize the inference pipeline to run efficiently on standard consumer-grade hardware (e.g., standard laptops with GPUs) rather than requiring expensive industrial servers."
    ]
    for o in objs: story.append(Paragraph("• " + o, style_bullet))
    
    story.append(Paragraph("<b>Scope:</b>", style_sub_heading))
    story.append(Paragraph("The system is specifically designed for deployment on active construction sites via fixed CCTV cameras or mobile monitoring stations.", style_justify))
    story.append(Paragraph("<b>In Scope:</b> Visual detection of PPE compliance, violation reporting, and real-time on-screen visualization.", style_justify))
    story.append(Paragraph("<b>Out of Scope:</b> Biometric identification (Facial Recognition for specific employee tracking) and thermal/night-vision analysis are not currently included.", style_justify))

    # 4. Literature Survey
    story.append(PageBreak())
    add_section("4. Literature Survey/Related Work")
    story.append(Paragraph("The evolution of Object Detection has been rapid, moving from slow, region-based approaches to fast, single-shot detectors.", style_justify))
    
    story.append(Paragraph("<b>[1] Redmon et al. (2016) - YOLO (You Only Look Once):</b>", style_sub_heading))
    story.append(Paragraph("Redmon revolutionized the field by framing object detection as a single regression problem, predicting bounding boxes and class probabilities directly from full images in one evaluation. This enabled real-time processing (45 FPS), a massive leap from previous methods.", style_justify))
    
    story.append(Paragraph("<b>[2] Ren et al. (2015) - Faster R-CNN:</b>", style_sub_heading))
    story.append(Paragraph("Introduced Region Proposal Networks (RPN) to improve accuracy. While Faster R-CNN set benchmarks for precision, its two-stage nature limits its speed (approx. 7 FPS), making it unsuitable for safety applications requiring millisecond-latency reactions.", style_justify))
    
    story.append(Paragraph("<b>[3] Ultralytics (2023) - YOLOv8:</b>", style_sub_heading))
    story.append(Paragraph("The chosen State-of-the-Art model for this project. YOLOv8 introduces 'anchor-free' detection, which simplifies the model architecture and improves generalization on objects with varying aspect ratios (like a person standing vs. bending). It also features a new loss function that speeds up convergence during training.", style_justify))
    

    # 5. Proposed System
    add_section("5. Proposed System")
    story.append(Paragraph("Vision Safesite serves as an automated 'Digital Safety Officer', tireless and omnipresent.", style_justify))
    story.append(Paragraph("<b>5.1 Key Features:</b>", style_sub_heading))
    story.append(Paragraph("• <b>Real-time Processing:</b> The system processes video streams at 30+ frames per second, ensuring no safety violations are missed between frames.", style_bullet))
    story.append(Paragraph("• <b>Multi-Class Awareness:</b> It distinguishes between static objects (Machinery, Cones) and dynamic actors (Workers), applying conditional logic only where appropriate.", style_bullet))
    story.append(Paragraph("• <b>Violation Logic Constraints:</b> The system applies logic rules: If a 'Person' is detected, check for 'Hardhat' and 'Vest' overlap. If missing -> Trigger Alert.", style_bullet))
    
    story.append(Paragraph("<b>5.2 Methodology:</b>", style_sub_heading))
    story.append(Paragraph("1. <b>Data Collection & Annotation:</b> Images were collected from the Roboflow 'Construction Site Safety' dataset and manually verified. Augmentations (rotation, brightness) were applied to increase dataset resilience.", style_bullet))
    story.append(Paragraph("3. <b>Inference & Visualization:</b> During runtime, the system draws Green bounding boxes for compliant workers and Red boxes for those violating safety protocols.", style_bullet))

    # 6. System Architecture
    story.append(PageBreak())
    add_section("6. System Architecture")
    story.append(Paragraph("The system follows a streamlined Computer Vision pipeline designed for low latency.", style_justify))
    steps = [
        "1. <b>Input Layer:</b> Raw video frames are captured from a USB Webcam or IP Camera stream via OpenCV.",
        "2. <b>Preprocessing Layer:</b> Frames are resized to the network's processing resolution (640x640), pixel values normalized (0-1), and channels reordered (BGR to RGB).",
        "3. <b>Model Layer (YOLOv8):</b> The distinct architectural blocks function here:\n   - <b>Backbone (CSPDarknet):</b> Extracts hierarchical features from the image.\n   - <b>Neck (PANet):</b> Fuses features from different scales to detect small objects (helmets) and large objects (trucks) equally well.\n   - <b>Head:</b> Predicts the final bounding box coordinates and class probabilities.",
        "4. <b>Post-Processing Layer:</b> Non-Maximum Suppression (NMS) filters out overlapping boxes and low-confidence predictions to ensure a clean output.",
        "5. <b>Application Layer:</b> The final logic layer interprets the detections, overlays the safety status graphics, and renders the frame to the display monitor."
    ]
    style_bullet_tight = ParagraphStyle(name='BulletTight', parent=style_justify, bulletIndent=20, leftIndent=30, spaceAfter=2, leading=12)

    for s in steps: story.append(Paragraph(s, style_bullet_tight))
    # Data Flow Image
    if os.path.exists("data_flow.png"):
        flow_img = Image("data_flow.png", width=450, height=112) # Slightly smaller to fit
        flow_img.hAlign = 'CENTER'
        story.append(Spacer(1, 2)) # Reduced spacer even more
        story.append(flow_img)
        story.append(Paragraph("Fig 1: System Data Flow Diagram", style_caption))
        story.append(Spacer(1, 0)) # Removed spacer below
    else:
        story.append(Paragraph("<b>Data Flow Summary:</b> Camera Sensor -> Frame Buffer -> Preprocessor -> GPU Inference -> Alert Logic Engine -> Display Interface.", style_justify))

    # 7. Hardware & Software (CONVERTED TO TABLES)
    # Removing PageBreak as per user request to start on Page 6 (after System Arch)
    # story.append(PageBreak())
    add_section("7. Hardware & Software to be used")
    story.append(Paragraph("To ensure smooth operation, the following hardware and software configurations are required. The system is designed to be lightweight but benefits significantly from GPU acceleration.", style_justify))
    
    # HARDWARE TABLE
    story.append(Paragraph("<b>7.1 Hardware Requirements</b>", style_sub_heading))
    story.append(Paragraph("Table 2: Hardware Requirements", style_caption))
    hw_data = [
        ["Component", "Minimum Requirement", "Recommended Specification"],
        ["Processor", "Intel Core i5 (8th Gen)", "Intel Core i7 / AMD Ryzen 7"],
        ["RAM", "8 GB DDR4", "16 GB DDR4 or higher"],
        ["GPU", "NVIDIA GTX 1050 (4GB)", "NVIDIA RTX 3060 (12GB)"],
        ["Camera", "720p USB Webcam", "1080p IP Camera with RTSP Support"],
        ["Storage", "256 GB SSD", "1 TB NVMe SSD for Dataset & Logs"]
    ]
    t_hw = Table(hw_data, colWidths=[120, 160, 180])
    t_hw.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('BACKGROUND', (0,0), (-1,0), colors.navy),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Times-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 10),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('PADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.whitesmoke, colors.white]),
    ]))
    story.append(t_hw)
    story.append(Spacer(1, 12))

    # SOFTWARE TABLE
    story.append(Paragraph("<b>7.2 Software Requirements</b>", style_sub_heading))
    story.append(Paragraph("Table 3: Software Requirements", style_caption))
    sw_data = [
        ["Component", "Specification and Version"],
        ["Operating System", "Windows 10/11 or Linux Ubuntu 20.04 LTS"],
        ["Programming Language", "Python 3.9+ (Type-safe and modern features)"],
        ["Deep Learning Framework", "PyTorch 2.0 (with CUDA support)"],
        ["YOLO Library", "Ultralytics YOLOv8"],
        ["Image Processing", "OpenCV (cv2) 4.8+"],
        ["IDE/Editor", "VS Code, PyCharm, or Jupyter Notebooks"]
    ]
    t_sw = Table(sw_data, colWidths=[140, 320])
    t_sw.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('BACKGROUND', (0,0), (-1,0), colors.navy),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Times-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 10),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('PADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.whitesmoke, colors.white]),
    ]))
    story.append(t_sw)

    # 8. Conclusion
    add_section("8. Conclusion")
    story.append(Paragraph("'Vision Safesite' successfully demonstrates the feasibility and impact of AI-driven safety monitoring. By automating compliance checks, it bridges the gap between organizational safety policy and on-site reality. The system's ability to operate in real-time with high accuracy proves that modern Deep Learning models are ready for industrial deployment.", style_justify))
    story.append(Paragraph("Reductions in accident rates not only save lives but also protect companies from liability and project delays. Vision Safesite stands as a testament to how technology can be harnessed for the greater good of worker welfare.", style_justify))
    
    story.append(Paragraph("<b>Future Scope:</b>", style_sub_heading))
    story.append(Paragraph("This project lays the groundwork for a comprehensive Site Safety Intelligence platform. Future enhancements will include:", style_justify))
    story.append(Paragraph("• <b>Cloud Dashboarding:</b> Integration with cloud services (AWS/Azure) to upload violation snapshots to a centralized dashboard for long-term trend analysis and multi-site comparison.", style_bullet))
    story.append(Paragraph("• <b>Action Recognition:</b> Implementing LSTM (Long Short-Term Memory) networks to detect unsafe behaviors beyond static objects, such as running, jumping, or climbing without a harness.", style_bullet))
    story.append(Paragraph("• <b>Access Control Integration:</b> Interfacing directly with site turnstiles to automatically deny entry to any worker not wearing their hardhat.", style_bullet))

    # 9. References
    add_section("9. References/Bibliography")
    refs = [
        "1. Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLOv8. GitHub repository. https://github.com/ultralytics/ultralytics",
        "2. Redmon, J., Divvala, S., Girshick, R., & Farhadi, A. (2016). You Only Look Once: Unified, Real-Time Object Detection. In Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR).",
        "3. Bochkovskiy, A., Wang, C. Y., & Liao, H. Y. M. (2020). YOLOv4: Optimal Speed and Accuracy of Object Detection. arXiv preprint arXiv:2004.10934.",
        "4. Roboflow Universe. (2024). Construction Site Safety Dataset. https://universe.roboflow.com",
        "5. Ren, S., He, K., Girshick, R., & Sun, J. (2015). Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks. Advances in neural information processing systems.",
        "6. OSHA. (2023). 'Worker Safety Statistics'. Occupational Safety and Health Administration. United States Department of Labor."
    ]
    for r in refs: story.append(Paragraph(r, style_justify))

    # --- BUILD ---
    doc.multiBuild(story, onFirstPage=draw_border, onLaterPages=draw_border)
    print(f"PDF generated: {filename}")

if __name__ == "__main__":
    create_synopsis()
