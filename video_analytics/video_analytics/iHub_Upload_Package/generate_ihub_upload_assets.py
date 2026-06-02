from pathlib import Path
from textwrap import wrap

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image as RLImage
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
MEDIA = ROOT / "portfolio_site" / "public" / "project-media"
DETECT = ROOT / "detect" / "shoplifting_allclasses"


slides = [
    {
        "title": "EyeSpot Video Analytics",
        "subtitle": "AI CCTV analytics for real-time retail security",
        "bullets": [
            "Transforms existing CCTV/IP cameras into an active AI security assistant.",
            "Detects shoplifting, weapons, crowding, staff absence and policy violations.",
            "Built for retail, enterprise and public safety environments.",
        ],
        "image": MEDIA / "hero-detection.jpg",
    },
    {
        "title": "Problem",
        "subtitle": "Passive cameras record incidents after it is too late",
        "bullets": [
            "Security teams cannot continuously monitor dozens of camera feeds with high accuracy.",
            "Retail shrink, shoplifting and safety incidents create direct financial and reputational loss.",
            "Traditional CCTV, motion alerts and manual review are reactive, slow and noisy.",
        ],
        "image": MEDIA / "industries-detection.jpg",
    },
    {
        "title": "Solution",
        "subtitle": "Real-time AI alerts from the cameras customers already own",
        "bullets": [
            "RTSP camera ingestion with AI inference, person tracking and behavior rules.",
            "Instant alerts with timestamped evidence frames in a web dashboard.",
            "Modular detections can be enabled per site, customer, camera and use case.",
        ],
        "image": MEDIA / "product-shoplifting-vector.jpg",
    },
    {
        "title": "MVP Architecture",
        "subtitle": "Working software stack already exists in the project",
        "bullets": [
            "Backend: Python, FastAPI, PyTorch, YOLO models and ByteTrack-style tracking.",
            "Frontend: React, Vite, TypeScript and Tailwind dashboard for alerts and review.",
            "Data flow: camera stream -> inference -> behavior engine -> alert store -> dashboard/WebSocket.",
        ],
        "image": MEDIA / "architecture-detection.jpg",
    },
    {
        "title": "Innovation And USP",
        "subtitle": "Timeline-based behavior intelligence, not simple frame detection",
        "bullets": [
            "Combines person detection, tracking, pose/body cues, zone rules and sustained evidence.",
            "Reduces false alarms by requiring corroborated behavior before creating alerts.",
            "Camera-agnostic, privacy-friendly and deployable on edge/on-premise infrastructure.",
        ],
        "image": MEDIA / "product-reid-tracking.jpg",
    },
    {
        "title": "Prototype Evidence",
        "subtitle": "Detection outputs and internal simulations are available",
        "bullets": [
            "Internal simulation tested multi-camera retail scenarios and low-latency alerting.",
            "Detection outputs include training batches, validation images, PR/F1 curves and results files.",
            "Dashboard pages include cameras, alerts, monitoring, analytics and shoplifting analysis.",
        ],
        "image": DETECT / "val_batch1_pred.jpg",
    },
    {
        "title": "Business Model",
        "subtitle": "B2B SaaS/PaaS with pilot, subscription and enterprise deployment revenue",
        "bullets": [
            "Paid pilot/PoC for customer validation and site-specific calibration.",
            "Monthly per-camera subscription for standard security and analytics modules.",
            "Enterprise revenue from on-prem deployment, API integration, support and custom AI models.",
        ],
        "image": MEDIA / "pricing-detection.jpg",
    },
    {
        "title": "Customers And Market",
        "subtitle": "Retail-first, expandable to enterprise and public safety",
        "bullets": [
            "Primary: supermarkets, retail chains, malls, warehouses and factories.",
            "Secondary: campuses, hospitals, corporate offices and public safety departments.",
            "Buyer: loss-prevention head, operations manager, security integrator or government department.",
        ],
        "image": MEDIA / "products-hero-detection.jpg",
    },
    {
        "title": "Competition",
        "subtitle": "Differentiated from traditional CCTV and narrow AI point solutions",
        "bullets": [
            "Traditional VMS/CCTV vendors record footage but usually lack flexible behavior intelligence.",
            "Retail-only AI startups focus on one niche; EyeSpot supports multiple security modules.",
            "EyeSpot works with existing cameras and supports edge/on-prem processing for privacy and cost.",
        ],
        "image": MEDIA / "product-custom-training.jpg",
    },
    {
        "title": "Support Needed From iHub",
        "subtitle": "Help move the MVP into pilots and production validation",
        "bullets": [
            "Retail/government pilot introductions and product-market validation.",
            "Mentoring for pricing, compliance, IP, cybersecurity and enterprise sales.",
            "GPU/edge infrastructure support, dataset expansion and model benchmarking support.",
        ],
        "image": MEDIA / "contact-detection.jpg",
    },
]


def font(size=40, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def draw_wrapped(draw, text, xy, width, font_obj, fill, line_gap=8):
    x, y = xy
    words = text.split()
    line = ""
    lines = []
    for word in words:
        test = f"{line} {word}".strip()
        if draw.textbbox((0, 0), test, font=font_obj)[2] <= width:
            line = test
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    for line in lines:
        draw.text((x, y), line, font=font_obj, fill=fill)
        y += font_obj.size + line_gap
    return y


def rounded_box(draw, box, fill, outline=None, radius=18, width=3):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def create_prototype_png():
    path = BASE / "EyeSpot_Prototype_Summary.png"
    img = Image.new("RGB", (1800, 1100), "#0f172a")
    draw = ImageDraw.Draw(img)

    title_font = font(58, bold=True)
    sub_font = font(28)
    heading_font = font(30, bold=True)
    body_font = font(24)
    small_font = font(20)

    draw.rectangle((0, 0, 1800, 150), fill="#111827")
    draw.text((70, 40), "EyeSpot Video Analytics", font=title_font, fill="#ffffff")
    draw.text((70, 105), "AI CCTV analytics for real-time retail security", font=sub_font, fill="#93c5fd")

    modules = [
        ("Existing CCTV/IP Camera", "RTSP stream from current customer cameras"),
        ("AI Inference Engine", "YOLO models, tracking, pose and behavior rules"),
        ("Risk & Evidence Fusion", "Sustained signals reduce single-frame false alerts"),
        ("Live Dashboard Alert", "Timestamped evidence, severity and review workflow"),
    ]
    x_positions = [80, 510, 940, 1370]
    colors_fill = ["#1e293b", "#1d4ed8", "#7c2d12", "#14532d"]
    for i, (heading, text) in enumerate(modules):
        x = x_positions[i]
        rounded_box(draw, (x, 210, x + 350, 415), colors_fill[i], outline="#38bdf8", radius=24, width=3)
        draw.text((x + 24, 235), heading, font=heading_font, fill="#ffffff")
        draw_wrapped(draw, text, (x + 24, 290), 305, body_font, "#e5e7eb")
        if i < len(modules) - 1:
            draw.line((x + 360, 312, x + 415, 312), fill="#60a5fa", width=6)
            draw.polygon([(x + 415, 312), (x + 392, 298), (x + 392, 326)], fill="#60a5fa")

    left_panel = (80, 490, 860, 970)
    right_panel = (940, 490, 1720, 970)
    rounded_box(draw, left_panel, "#ffffff", radius=22)
    rounded_box(draw, right_panel, "#ffffff", radius=22)
    draw.text((120, 525), "MVP Modules", font=heading_font, fill="#0f172a")
    module_lines = [
        "Shoplifting / concealment detection",
        "Weapon and high-risk object detection",
        "Queue, zone and crowd intelligence",
        "Staff absence and compliance alerts",
        "Camera management and alert history",
        "Human review and retraining workflow",
    ]
    y = 585
    for line in module_lines:
        draw.ellipse((120, y + 5, 140, y + 25), fill="#2563eb")
        draw.text((158, y), line, font=body_font, fill="#111827")
        y += 55

    draw.text((980, 525), "Current Technical Stack", font=heading_font, fill="#0f172a")
    stack_lines = [
        "Backend: Python, FastAPI, PyTorch",
        "Vision: YOLO models + ByteTrack-style tracking",
        "Frontend: React, Vite, TypeScript, Tailwind CSS",
        "Storage: alert/event logs with evidence frames",
        "Deployment: edge/on-prem or cloud options",
        "Prototype status: MVP with dashboard and outputs",
    ]
    y = 585
    for line in stack_lines:
        draw.rectangle((980, y + 5, 1000, y + 25), fill="#16a34a")
        draw.text((1018, y), line, font=body_font, fill="#111827")
        y += 55

    draw.rectangle((0, 1030, 1800, 1100), fill="#111827")
    draw.text(
        (70, 1050),
        "Upload note: this image summarizes the prototype flow for iHub. Pitch deck PDF/PPTX is included in the same folder.",
        font=small_font,
        fill="#cbd5e1",
    )
    img.save(path, quality=92, optimize=True)
    return path


def set_textbox(shape, title, subtitle=None, bullets=None):
    tf = shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = title
    p.font.bold = True
    p.font.size = Pt(33)
    p.font.color.rgb = RGBColor(15, 23, 42)
    if subtitle:
        p = tf.add_paragraph()
        p.text = subtitle
        p.font.size = Pt(16)
        p.font.color.rgb = RGBColor(37, 99, 235)
        p.space_after = Pt(10)
    for item in bullets or []:
        p = tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(18)
        p.font.color.rgb = RGBColor(31, 41, 55)
        p.space_after = Pt(9)


def create_pptx():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    for slide_data in slides:
        slide = prs.slides.add_slide(blank)
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = RGBColor(248, 250, 252)

        slide.shapes.add_shape(1, 0, 0, Inches(13.333), Inches(0.22)).fill.solid()
        slide.shapes[-1].fill.fore_color.rgb = RGBColor(37, 99, 235)
        slide.shapes[-1].line.fill.background()

        text_box = slide.shapes.add_textbox(Inches(0.65), Inches(0.65), Inches(6.3), Inches(5.9))
        set_textbox(text_box, slide_data["title"], slide_data["subtitle"], slide_data["bullets"])

        image_path = slide_data.get("image")
        if image_path and image_path.exists():
            try:
                slide.shapes.add_picture(str(image_path), Inches(7.35), Inches(1.05), width=Inches(5.35), height=Inches(4.85))
            except Exception:
                pass

        footer = slide.shapes.add_textbox(Inches(0.65), Inches(6.95), Inches(12), Inches(0.3))
        tf = footer.text_frame
        tf.text = "EyeSpot Video Analytics | iHub Application Pitch Deck"
        tf.paragraphs[0].font.size = Pt(10)
        tf.paragraphs[0].font.color.rgb = RGBColor(100, 116, 139)
        tf.paragraphs[0].alignment = PP_ALIGN.RIGHT

    out = BASE / "EyeSpot_iHub_Pitch_Deck.pptx"
    prs.save(out)
    return out


def create_pdf(prototype_png):
    out = BASE / "EyeSpot_iHub_Pitch_Deck.pdf"
    doc = SimpleDocTemplate(
        str(out),
        pagesize=landscape(A4),
        rightMargin=0.45 * inch,
        leftMargin=0.45 * inch,
        topMargin=0.38 * inch,
        bottomMargin=0.35 * inch,
    )
    base_styles = getSampleStyleSheet()
    title = ParagraphStyle(
        "DeckTitle",
        parent=base_styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=26,
        leading=31,
        textColor=colors.HexColor("#0f172a"),
        alignment=TA_CENTER,
    )
    subtitle = ParagraphStyle(
        "DeckSubtitle",
        parent=base_styles["Heading2"],
        fontName="Helvetica",
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#2563eb"),
        alignment=TA_CENTER,
        spaceAfter=14,
    )
    heading = ParagraphStyle(
        "Heading",
        parent=base_styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=27,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=8,
    )
    body = ParagraphStyle(
        "Body",
        parent=base_styles["BodyText"],
        fontName="Helvetica",
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#1f2937"),
    )

    story = []
    story.append(Paragraph("EyeSpot Video Analytics", title))
    story.append(Paragraph("AI CCTV analytics for real-time retail security", subtitle))
    story.append(RLImage(str(prototype_png), width=9.25 * inch, height=5.65 * inch))
    story.append(PageBreak())

    for idx, slide_data in enumerate(slides[1:], start=2):
        story.append(Paragraph(slide_data["title"], heading))
        story.append(Paragraph(slide_data["subtitle"], subtitle))
        rows = []
        for item in slide_data["bullets"]:
            rows.append([Paragraph(f"- {item}", body)])
        table = Table(rows, colWidths=[9.0 * inch])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#e2e8f0")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 12),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        story.append(table)
        image_path = slide_data.get("image")
        if image_path and image_path.exists():
            story.append(Spacer(1, 0.18 * inch))
            story.append(RLImage(str(image_path), width=4.85 * inch, height=2.8 * inch))
        if idx < len(slides):
            story.append(PageBreak())

    doc.build(story)
    return out


def create_plain_text_answers():
    md_path = BASE / "iHub_Form_Answers_EyeSpot.md"
    txt_path = BASE / "iHub_Form_Answers_EyeSpot.txt"
    text = md_path.read_text(encoding="utf-8")
    text = text.replace("# ", "").replace("## ", "").replace("### ", "")
    txt_path.write_text(text, encoding="utf-8")
    return txt_path


def main():
    png = create_prototype_png()
    pptx = create_pptx()
    pdf = create_pdf(png)
    txt = create_plain_text_answers()
    for path in [png, pptx, pdf, txt]:
        print(f"{path.name}: {path.stat().st_size / (1024 * 1024):.2f} MB")


if __name__ == "__main__":
    main()
