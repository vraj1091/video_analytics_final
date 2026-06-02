from pathlib import Path
from textwrap import wrap
from datetime import date

from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_AUTO_SIZE
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.shared import Inches as DocxInches
from docx.shared import Pt as DocxPt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
MEDIA = ROOT / "portfolio_site" / "public" / "project-media"
DETECT = ROOT / "detect" / "shoplifting_allclasses"
VAL = ROOT / "detect" / "val10"

TODAY = date.today().strftime("%d %B %Y")

BRAND = {
    "navy": "#07111f",
    "midnight": "#0f172a",
    "blue": "#2563eb",
    "cyan": "#22d3ee",
    "green": "#16a34a",
    "amber": "#f59e0b",
    "red": "#dc2626",
    "slate": "#334155",
    "muted": "#64748b",
    "soft": "#f8fafc",
}


FORM_ANSWERS = [
    (
        "Title of Innovation",
        "EyeSpot AI Video Analytics for Proactive CCTV Security",
    ),
    (
        "Stage of Innovation",
        "Prototype/Minimum Viable Product (MVP). The project has working backend services, a web dashboard, AI detection modules, detection outputs and internal simulation material. If the portal option is worded differently, select Validation / MVP.",
    ),
    (
        "Domain of Innovation",
        "Artificial Intelligence / Machine Learning / Computer Vision / Safety and Security / Retail Tech. If only broad options are available, select Information Technology / ICT or AI/ML.",
    ),
    (
        "Briefly Explain Your Idea",
        "EyeSpot converts existing CCTV/IP camera networks into a proactive AI security and operations platform. It connects to RTSP camera feeds and applies computer vision, person tracking and behavior rules to detect shoplifting gestures, weapon presence, crowding, queue build-up, staff absence, restricted-zone entry and policy violations. Instead of only recording video for later review, EyeSpot sends real-time alerts with timestamped evidence to a web dashboard so security teams can respond during the incident. The MVP includes a FastAPI backend, React dashboard, camera management, alert history, zone intelligence, YOLO/ByteTrack-style detection logic and saved prototype outputs.",
    ),
    (
        "Elevator Pitch",
        "EyeSpot helps retailers, campuses and public facilities prevent losses and safety incidents by turning their existing CCTV cameras into real-time AI alert systems that detect suspicious behavior, weapons, crowding and compliance risks without replacing camera hardware.",
    ),
    (
        "How Is The Idea Innovative / USP Of The Idea?",
        "EyeSpot is different from basic CCTV analytics because it uses timeline-based behavior intelligence rather than only single-frame detection. The system combines person/object detection, tracking, pose/body movement, zone context, sustained evidence and human review before creating high-risk alerts. This helps reduce false alarms and makes alerts more useful for real security teams. The platform is camera-agnostic, supports edge/on-prem deployment for privacy, and allows different AI modules to be enabled per camera or customer. The same core engine can support shoplifting, weapons, PPE/staff compliance, queue analytics and custom industry detections.",
    ),
    (
        "What Is The Business Model? OR How Will You Generate Revenue?",
        "EyeSpot will generate revenue through a B2B SaaS/PaaS model. Customers can start with a paid pilot and then move to a monthly per-camera subscription. Suggested India pricing is INR 2,000 to 3,000 per camera per month for standard modules, with custom enterprise pricing for 100+ cameras, self-hosted deployments, API integration and custom AI models. Additional revenue will come from setup/integration fees, annual support, premium detection modules, model retraining, compliance reports and partnerships with CCTV installers/security system integrators.",
    ),
    (
        "Who Are Your Competitors And How Are You Different From Them?",
        "Competitors include traditional CCTV/VMS vendors such as Hikvision, Dahua, Avigilon, Genetec and BriefCam, retail loss-prevention AI startups, and manual security monitoring services. EyeSpot is different because it is software-first and works with existing cameras, reducing hardware replacement cost. Unlike basic motion detection, it uses multi-signal behavior intelligence with tracking, zone context and evidence history. Unlike narrow retail-only tools, the platform can support retail, warehouse, campus and government safety use cases. It can also be deployed on edge/on-prem infrastructure for privacy and lower bandwidth cost.",
    ),
    (
        "What Kind Of Support Are You Looking For?",
        "Select B2B and B2G. Also select B2B2C / Marketplace / Aggregator only if you plan to sell through CCTV installers, security system integrators, malls or managed service partners. Do not select B2C unless the portal requires it.",
    ),
]


SECTIONS = [
    (
        "Executive Summary",
        [
            "EyeSpot Video Analytics is an AI-enabled CCTV intelligence platform that helps organizations move from passive recording to proactive incident prevention.",
            "The system uses existing IP/CCTV cameras and adds a software intelligence layer for real-time detection of shoplifting, weapons, crowding, staff absence, restricted-zone entry and compliance risks.",
            "The current project is suitable for the i-Hub Startup Srujan/S4 stage because it has crossed the idea-only phase and has an MVP-level software stack, prototype outputs and internal simulation material.",
        ],
    ),
    (
        "Problem And Need",
        [
            "Security cameras are widely installed, but most of them only provide evidence after an incident has occurred. Human monitoring becomes ineffective when operators must watch many feeds continuously.",
            "Retailers face shrinkage and shoplifting risk; campuses and public facilities face safety, crowd and compliance risks; warehouses and factories face PPE, restricted-area and staff-safety risks.",
            "The market needs a lower-cost, camera-agnostic solution that can use existing CCTV infrastructure and generate actionable alerts without forcing new hardware replacement.",
        ],
    ),
    (
        "Proposed Solution",
        [
            "EyeSpot ingests RTSP camera feeds and processes them through a computer vision pipeline using detection, tracking, zone rules and event scoring.",
            "When the AI identifies sustained high-risk behavior, it creates an alert with timestamp, camera, severity, evidence frame and review workflow.",
            "The web dashboard provides camera monitoring, alerts, analytics, behavior intelligence and a path for human review and model improvement.",
        ],
    ),
    (
        "Technology Architecture",
        [
            "Backend: Python, FastAPI, PyTorch, asynchronous services, alert/event APIs and camera-processing workers.",
            "AI pipeline: YOLO-family object/person detection, ByteTrack-style tracking, pose/body movement cues and behavior-rule fusion.",
            "Frontend: React, Vite, TypeScript and Tailwind dashboard for cameras, alerts, monitoring, analytics, reports and shoplifting analysis.",
            "Deployment: edge/on-premise or cloud-assisted deployment, designed to minimize raw video movement and preserve privacy.",
        ],
    ),
    (
        "Innovation And Defensibility",
        [
            "The main innovation is a multi-signal temporal scoring system. EyeSpot does not trigger only because one object appears in one frame; it correlates tracking, zone context and behavior over time.",
            "This approach is better suited for real-world security because false alerts create operator fatigue and reduce trust in AI systems.",
            "The modular architecture also allows customer-specific AI modules, confidence thresholds, deployment options and retraining workflows.",
        ],
    ),
    (
        "Target Customers And Market",
        [
            "Primary target customers: supermarkets, retail chains, malls, warehouses, factories, campuses, hospitals, corporate offices and government facilities.",
            "Initial go-to-market should focus on 3 to 5 pilot sites in Gujarat where existing CCTV infrastructure can be upgraded quickly.",
            "The buyer persona includes loss-prevention heads, facility managers, security officers, IT admins, mall operators, CCTV integrators and government safety departments.",
        ],
    ),
    (
        "Business Model",
        [
            "Phase 1: paid pilot/PoC for 5 to 25 cameras with deployment, dashboard access and pilot report.",
            "Phase 2: monthly per-camera SaaS/PaaS subscription with standard modules and support.",
            "Phase 3: enterprise/on-premise annual contracts, custom AI models, API integration, support SLA and channel partnerships with security integrators.",
        ],
    ),
    (
        "Grant Utilization Plan",
        [
            "The recommended grant ask is INR 10 lakhs under a product-market validation plan. This can be adjusted if the portal requires a different amount.",
            "Funds should be used for dataset expansion, GPU/edge infrastructure, model testing, pilot deployment, cybersecurity hardening, IP/legal work and sales/demo material.",
            "The objective of the grant period is to convert the current MVP into a validated pilot-ready product with measurable results and customer references.",
        ],
    ),
    (
        "12 Month Milestones",
        [
            "Months 1-2: harden MVP, prepare deployment package, finalize pilot success metrics and collect additional labeled data.",
            "Months 3-5: deploy controlled pilot at 1 or 2 sites, improve false-positive handling and create pilot reports.",
            "Months 6-8: expand detections, improve dashboard workflows, add integrations and run customer demos.",
            "Months 9-12: convert pilots into paid subscriptions, prepare enterprise pricing, compliance material and investor/customer pitch assets.",
        ],
    ),
    (
        "Expected Impact",
        [
            "Reduced incident response time by moving alerts from post-incident review to real-time action.",
            "Better utilization of existing CCTV infrastructure without immediate camera replacement.",
            "Potential to reduce manual video review effort, improve security awareness and create an India-built AI video analytics product for enterprise and government use.",
        ],
    ),
]


SLIDES = [
    ("EyeSpot Video Analytics", "AI CCTV analytics for proactive retail and public safety", ["Grant-ready MVP for i-Hub Startup Srujan/S4", "Existing CCTV -> AI inference -> real-time alerts", "B2B/B2G product with pilot-to-subscription revenue"], MEDIA / "hero-detection.jpg"),
    ("The Problem", "CCTV records incidents but rarely prevents them", ["Human operators miss events across many camera feeds", "Retail theft, crowding, weapon threats and compliance breaches need faster response", "Existing systems are often hardware-heavy, reactive and expensive to upgrade"], MEDIA / "industries-detection.jpg"),
    ("The Solution", "Convert existing cameras into an AI security assistant", ["RTSP camera ingestion without mandatory camera replacement", "AI detection for shoplifting, weapons, crowding, staff absence and restricted zones", "Timestamped evidence and severity alerts inside a web dashboard"], DETECT / "val_batch1_pred.jpg"),
    ("Why Now", "AI vision and edge compute are ready for real deployments", ["Security budgets are moving toward automation and prevention", "Computer vision models can now track people, objects and behavior in real time", "Edge/on-prem inference lowers bandwidth cost and improves privacy"], MEDIA / "architecture-detection.jpg"),
    ("Innovation", "Timeline-based behavior intelligence", ["Combines object/person detection, tracking, pose cues, zones and sustained evidence", "Designed to reduce alert fatigue from single-frame false positives", "Human review loop enables safer model improvement and retraining"], MEDIA / "product-reid-tracking.jpg"),
    ("Product Modules", "One engine, multiple security use cases", ["Retail theft and concealment behavior", "Weapon and high-risk object detection", "Queue, crowd, zone and staff-compliance analytics"], MEDIA / "product-shoplifting-vector.jpg"),
    ("MVP Status", "Working software assets already exist", ["FastAPI backend, React dashboard, camera and alert workflows", "YOLO/ByteTrack-style AI pipeline and saved detection outputs", "Internal simulation material for multi-camera retail scenarios"], VAL / "val_batch0_pred.jpg"),
    ("Market And Customers", "Retail-first, expandable to enterprise and government", ["Initial customers: retail chains, malls, warehouses, campuses and public facilities", "Buyer: security head, facility manager, operations leader or system integrator", "Gujarat pilots can validate India-first deployment and pricing"], MEDIA / "products-hero-detection.jpg"),
    ("Business Model", "Pilot -> subscription -> enterprise contracts", ["Paid pilot for 5 to 25 cameras", "Monthly per-camera software subscription", "Enterprise revenue from on-prem deployment, APIs, support and custom models"], MEDIA / "pricing-detection.jpg"),
    ("Competition", "Differentiated from CCTV vendors and point solutions", ["Traditional VMS records and searches video, EyeSpot alerts on behavior", "Narrow AI tools solve one use case, EyeSpot supports modular security intelligence", "Works with existing cameras and can run on edge/on-prem infrastructure"], MEDIA / "product-custom-training.jpg"),
    ("Grant Use", "Move MVP to validated pilots", ["Dataset expansion and model validation", "Edge/GPU deployment and cybersecurity hardening", "Pilot implementation, reporting, IP/legal and go-to-market material"], MEDIA / "contact-detection.jpg"),
    ("The Ask", "Support to reach product-market validation", ["Recommended grant ask: INR 10 lakhs, adjustable to portal limits", "Goal: 1-3 pilots, validated metrics and first paid conversions", "Outcome: Gujarat-built AI video analytics product for safety and loss prevention"], MEDIA / "about-detection.jpg"),
]


def hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def font(size=40, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def draw_text_box(draw, text, xy, width, font_obj, fill, line_gap=10, max_lines=None):
    x, y = xy
    words = text.split()
    lines = []
    line = ""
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
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=font_obj, fill=fill)
        y += font_obj.size + line_gap
    return y


def crop_fill(image_path, size):
    img = Image.open(image_path).convert("RGB")
    target_w, target_h = size
    scale = max(target_w / img.width, target_h / img.height)
    resized = img.resize((int(img.width * scale), int(img.height * scale)), Image.Resampling.LANCZOS)
    left = (resized.width - target_w) // 2
    top = (resized.height - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


def rounded(draw, box, fill, outline=None, radius=24, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def paste_rounded(base, img, box, radius=32):
    x1, y1, x2, y2 = box
    img = img.resize((x2 - x1, y2 - y1), Image.Resampling.LANCZOS)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width, img.height), radius=radius, fill=255)
    base.paste(img, (x1, y1), mask)


def create_prototype_poster():
    out = BASE / "01_EyeSpot_Grant_Prototype_Poster.png"
    w, h = 3840, 2160
    img = Image.new("RGB", (w, h), BRAND["navy"])
    draw = ImageDraw.Draw(img)

    bg_path = MEDIA / "hero-detection.jpg"
    if bg_path.exists():
        bg = crop_fill(bg_path, (w, h)).filter(ImageFilter.GaussianBlur(8))
        overlay = Image.new("RGB", (w, h), BRAND["navy"])
        img = Image.blend(bg, overlay, 0.72)
        draw = ImageDraw.Draw(img)

    title_f = font(110, True)
    subtitle_f = font(46)
    h_f = font(46, True)
    body_f = font(34)
    small_f = font(27)
    badge_f = font(30, True)

    draw.rectangle((0, 0, w, 210), fill=(7, 17, 31))
    draw.text((130, 58), "EyeSpot Video Analytics", font=title_f, fill="white")
    draw.text((130, 150), "Grant-ready MVP | AI CCTV analytics for proactive retail, enterprise and public safety", font=subtitle_f, fill="#bae6fd")

    # Main dashboard mockup
    left = (130, 290, 2020, 1325)
    rounded(draw, left, "#0b1220", outline="#38bdf8", radius=38, width=5)
    draw.text((180, 335), "Live AI Detection Feed", font=h_f, fill="white")
    draw.text((180, 392), "Prototype evidence: object/person detection with behavior scoring", font=small_f, fill="#cbd5e1")
    detect_path = DETECT / "val_batch1_pred.jpg"
    if not detect_path.exists():
        detect_path = VAL / "val_batch0_pred.jpg"
    if detect_path.exists():
        paste_rounded(img, crop_fill(detect_path, (1720, 720)), (180, 460, 1900, 1180), radius=24)
    # Alert strip
    rounded(draw, (180, 1205, 1900, 1285), "#7f1d1d", outline="#fca5a5", radius=18, width=2)
    draw.text((220, 1227), "CRITICAL ALERT", font=badge_f, fill="white")
    draw.text((535, 1228), "Suspicious concealment pattern | Camera 04 | Evidence stored for review", font=small_f, fill="#fee2e2")

    # Right value card
    right = (2120, 290, 3710, 1325)
    rounded(draw, right, "#f8fafc", radius=38)
    draw.text((2185, 340), "What i-Hub Support Enables", font=h_f, fill=BRAND["midnight"])
    points = [
        ("Pilot Deployment", "Deploy EyeSpot on 1-3 real sites using existing CCTV feeds."),
        ("Model Validation", "Improve dataset quality, false-positive handling and benchmark reports."),
        ("Productization", "Harden dashboard, APIs, security, documentation and customer onboarding."),
        ("Market Access", "Create Gujarat-first B2B/B2G references for retail and public safety."),
    ]
    y = 430
    colors_list = ["#2563eb", "#16a34a", "#f59e0b", "#dc2626"]
    for idx, (head, body) in enumerate(points):
        rounded(draw, (2185, y, 3645, y + 160), "white", outline="#dbeafe", radius=22, width=2)
        draw.ellipse((2225, y + 44, 2295, y + 114), fill=colors_list[idx])
        draw.text((2325, y + 28), head, font=badge_f, fill=BRAND["midnight"])
        draw_text_box(draw, body, (2325, y + 77), 1180, small_f, BRAND["slate"], line_gap=4)
        y += 190

    # Architecture band
    arch = (130, 1420, 3710, 1845)
    rounded(draw, arch, "#ffffff", radius=35)
    draw.text((185, 1470), "Prototype Architecture", font=h_f, fill=BRAND["midnight"])
    steps = [
        ("Existing CCTV", "RTSP/IP feeds"),
        ("AI Inference", "YOLO + tracking"),
        ("Behavior Fusion", "zones + timeline"),
        ("Evidence Store", "alerts + frames"),
        ("Dashboard", "review + action"),
    ]
    sx = 185
    sy = 1565
    box_w = 610
    for i, (a, b) in enumerate(steps):
        x = sx + i * 690
        rounded(draw, (x, sy, x + box_w, sy + 190), "#eff6ff", outline="#bfdbfe", radius=22, width=3)
        draw.text((x + 35, sy + 35), a, font=badge_f, fill=BRAND["midnight"])
        draw.text((x + 35, sy + 95), b, font=body_f, fill=BRAND["slate"])
        if i < len(steps) - 1:
            draw.line((x + box_w + 20, sy + 95, x + box_w + 75, sy + 95), fill=BRAND["blue"], width=8)
            draw.polygon([(x + box_w + 85, sy + 95), (x + box_w + 55, sy + 75), (x + box_w + 55, sy + 115)], fill=BRAND["blue"])

    # Bottom proof metrics
    metrics = [
        ("MVP Stage", "Backend + dashboard + detection outputs"),
        ("No New Cameras", "Works with existing CCTV/IP infrastructure"),
        ("Grant Ask", "Recommended INR 10 lakhs, adjustable"),
        ("Revenue Model", "Pilot + per-camera subscription + enterprise"),
    ]
    y = 1910
    for i, (m, v) in enumerate(metrics):
        x = 130 + i * 925
        rounded(draw, (x, y, x + 835, y + 160), "#0f172a", outline="#334155", radius=22, width=2)
        draw.text((x + 34, y + 28), m, font=badge_f, fill="#67e8f9")
        draw_text_box(draw, v, (x + 34, y + 80), 755, small_f, "#e2e8f0", line_gap=2)

    img.save(out, quality=94, optimize=True)
    return out


def create_one_page_png():
    out = BASE / "02_EyeSpot_One_Page_Grant_Summary.png"
    w, h = 2480, 3508
    img = Image.new("RGB", (w, h), "#f8fafc")
    draw = ImageDraw.Draw(img)
    title_f = font(84, True)
    h_f = font(42, True)
    body_f = font(30)
    small_f = font(25)

    draw.rectangle((0, 0, w, 470), fill=BRAND["navy"])
    draw.text((130, 95), "EyeSpot Video Analytics", font=title_f, fill="white")
    draw.text((130, 205), "AI CCTV analytics for proactive security, retail loss prevention and public safety", font=h_f, fill="#bae6fd")
    draw_text_box(draw, "Grant-ready MVP for i-Hub Startup Srujan / S4 support: moving from validation-stage prototype to pilot deployments and product-market readiness.", (130, 300), 1600, body_f, "#e2e8f0", line_gap=6)
    badge_x = 1840
    rounded(draw, (badge_x, 95, 2350, 355), "#1d4ed8", outline="#60a5fa", radius=28, width=3)
    draw.text((badge_x + 52, 132), "Recommended Ask", font=small_f, fill="#dbeafe")
    draw.text((badge_x + 52, 190), "INR 10 Lakhs", font=h_f, fill="white")
    draw.text((badge_x + 52, 258), "Adjustable to portal limits", font=small_f, fill="#dbeafe")

    cards = [
        ("Problem", ["Passive CCTV records evidence after an incident.", "Manual monitoring fails across many camera feeds.", "Retail shrink, weapons, crowding and compliance risks need faster response."]),
        ("Solution", ["Use existing RTSP/IP cameras.", "Run AI detection, tracking and behavior scoring.", "Send timestamped alerts and evidence to a web dashboard."]),
        ("Innovation", ["Timeline-based behavior intelligence.", "Multi-signal corroboration reduces false alerts.", "Modular detections per camera/customer."]),
        ("Business Model", ["Paid pilot/PoC.", "Monthly per-camera subscription.", "Enterprise on-prem, APIs, support and custom models."]),
        ("Target Users", ["Retail chains, malls and supermarkets.", "Warehouses, campuses, hospitals and factories.", "Government/public safety facilities."]),
        ("Grant Use", ["Dataset expansion and model validation.", "GPU/edge pilot infrastructure.", "Cybersecurity, IP/legal and go-to-market material."]),
    ]
    x0, y0 = 130, 570
    card_w, card_h = 1065, 395
    for idx, (head, bullets) in enumerate(cards):
        x = x0 + (idx % 2) * 1190
        y = y0 + (idx // 2) * 485
        rounded(draw, (x, y, x + card_w, y + card_h), "white", outline="#dbeafe", radius=28, width=3)
        draw.text((x + 42, y + 36), head, font=h_f, fill=BRAND["midnight"])
        yy = y + 105
        for b in bullets:
            draw.ellipse((x + 48, yy + 11, x + 70, yy + 33), fill=BRAND["blue"])
            yy = draw_text_box(draw, b, (x + 92, yy), 890, body_f, BRAND["slate"], line_gap=3, max_lines=2) + 10

    # Technical row
    y = 2085
    rounded(draw, (130, y, 2350, y + 545), BRAND["midnight"], radius=32)
    draw.text((180, y + 48), "Technical Readiness", font=h_f, fill="white")
    tech = [
        "Backend: Python, FastAPI, PyTorch services",
        "Frontend: React, Vite, TypeScript dashboard",
        "AI: YOLO-family detection + ByteTrack-style tracking",
        "Use cases: shoplifting, weapon, queue, staff absence, zone alerts",
        "Deployment: edge/on-prem or cloud-assisted",
        "Evidence: prototype outputs, validation images and internal simulations",
    ]
    yy = y + 130
    for i, t in enumerate(tech):
        col = i % 2
        row = i // 2
        x = 180 + col * 1085
        yy = y + 140 + row * 105
        draw.rectangle((x, yy + 9, x + 30, yy + 39), fill="#22c55e")
        draw_text_box(draw, t, (x + 55, yy), 960, body_f, "#e2e8f0", line_gap=2)

    # Roadmap
    y = 2740
    draw.text((130, y), "12-Month Grant Roadmap", font=h_f, fill=BRAND["midnight"])
    roadmap = [
        ("M1-M2", "MVP hardening, deployment package, data labeling plan"),
        ("M3-M5", "Pilot deployment, false-positive tuning, pilot report"),
        ("M6-M8", "Integrations, advanced dashboard workflows, customer demos"),
        ("M9-M12", "Paid conversions, compliance material, investor/customer pitch"),
    ]
    x = 130
    for step, desc in roadmap:
        rounded(draw, (x, y + 85, x + 520, y + 395), "white", outline="#cbd5e1", radius=24, width=3)
        draw.text((x + 34, y + 120), step, font=h_f, fill=BRAND["blue"])
        draw_text_box(draw, desc, (x + 34, y + 190), 440, body_f, BRAND["slate"], line_gap=6)
        x += 565

    draw.text((130, 3355), "Prepared for startup/grant application use | Generated from the EyeSpot project repository", font=small_f, fill=BRAND["muted"])
    img.save(out, quality=94, optimize=True)
    return out


def pdf_styles():
    styles = getSampleStyleSheet()
    return {
        "cover_title": ParagraphStyle("cover_title", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=31, leading=36, alignment=TA_CENTER, textColor=colors.HexColor(BRAND["midnight"])),
        "cover_sub": ParagraphStyle("cover_sub", parent=styles["Heading2"], fontName="Helvetica", fontSize=15, leading=20, alignment=TA_CENTER, textColor=colors.HexColor(BRAND["blue"])),
        "h1": ParagraphStyle("h1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=18, leading=23, textColor=colors.HexColor(BRAND["midnight"]), spaceBefore=8, spaceAfter=7),
        "h2": ParagraphStyle("h2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=14, leading=18, textColor=colors.HexColor(BRAND["blue"]), spaceBefore=7, spaceAfter=5),
        "body": ParagraphStyle("body", parent=styles["BodyText"], fontName="Helvetica", fontSize=10.5, leading=14.2, textColor=colors.HexColor("#1f2937"), spaceAfter=5),
        "small": ParagraphStyle("small", parent=styles["BodyText"], fontName="Helvetica", fontSize=9, leading=12, textColor=colors.HexColor(BRAND["muted"])),
        "center": ParagraphStyle("center", parent=styles["BodyText"], fontName="Helvetica", fontSize=11, leading=15, alignment=TA_CENTER, textColor=colors.HexColor("#1f2937")),
    }


def create_grant_proposal_pdf(poster_path):
    out = BASE / "03_EyeSpot_Grant_Proposal_DPR.pdf"
    doc = SimpleDocTemplate(str(out), pagesize=A4, rightMargin=0.55 * inch, leftMargin=0.55 * inch, topMargin=0.55 * inch, bottomMargin=0.5 * inch)
    st = pdf_styles()
    story = []
    story.append(Spacer(1, 0.35 * inch))
    story.append(Paragraph("EyeSpot Video Analytics", st["cover_title"]))
    story.append(Paragraph("Grant Proposal / Detailed Project Report", st["cover_sub"]))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("AI CCTV analytics for proactive retail security, enterprise safety and public infrastructure monitoring", st["center"]))
    story.append(Spacer(1, 0.18 * inch))
    story.append(RLImage(str(poster_path), width=6.9 * inch, height=3.88 * inch))
    story.append(Spacer(1, 0.18 * inch))
    info = [
        ["Application Stage", "Prototype / Minimum Viable Product (MVP)"],
        ["Recommended Program Fit", "Startup Srujan Seed Support (S4) / PoC-to-market validation"],
        ["Recommended Grant Ask", "INR 10 lakhs, adjustable to portal limits"],
        ["Support Type", "B2B, B2G, optional B2B2C/channel partner route"],
        ["Prepared On", TODAY],
    ]
    table = Table(info, colWidths=[2.15 * inch, 4.75 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#e0f2fe")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor(BRAND["midnight"])),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(table)
    story.append(PageBreak())

    for title, bullets in SECTIONS:
        story.append(Paragraph(title, st["h1"]))
        for bullet in bullets:
            story.append(Paragraph(f"- {bullet}", st["body"]))
        if title == "Technology Architecture":
            stack = [
                ["Layer", "Implementation"],
                ["Camera Input", "Existing CCTV/IP cameras using RTSP video streams"],
                ["AI Engine", "YOLO-family detection, tracking, pose/body cues and behavior scoring"],
                ["Backend", "Python, FastAPI, PyTorch services and alert/event APIs"],
                ["Frontend", "React + Vite + TypeScript dashboard"],
                ["Deployment", "Edge/on-premise preferred for privacy; cloud-assisted options possible"],
            ]
            t = Table(stack, colWidths=[1.55 * inch, 5.35 * inch])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(BRAND["midnight"])),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(Spacer(1, 0.05 * inch))
            story.append(t)
        if title == "Grant Utilization Plan":
            grant = [
                ["Head", "Amount (INR)", "Purpose"],
                ["Dataset expansion and annotation", "2,00,000", "Hard negatives, retail scenarios, behavior labels"],
                ["GPU/edge pilot infrastructure", "2,50,000", "Pilot hardware/cloud/edge compute and storage"],
                ["Model validation and testing", "1,50,000", "Benchmarking, false-positive tuning, QA"],
                ["Pilot deployment and integration", "1,50,000", "Site setup, camera integration, reporting"],
                ["Cybersecurity, IP and legal", "1,00,000", "Policies, agreements, IP filing support"],
                ["Product UI/docs/go-to-market", "1,50,000", "Pitch/demo assets, sales material, onboarding docs"],
            ]
            t = Table(grant, colWidths=[2.45 * inch, 1.2 * inch, 3.25 * inch])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(BRAND["midnight"])),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]))
            story.append(Spacer(1, 0.05 * inch))
            story.append(t)
        story.append(Spacer(1, 0.08 * inch))

    story.append(Paragraph("Risk Mitigation", st["h1"]))
    risks = [
        ["Risk", "Mitigation"],
        ["False positives in sensitive security use cases", "Use multi-signal scoring, human review and conservative alert thresholds."],
        ["Customer privacy concerns", "Prefer edge/on-prem inference and store only evidence frames/events where possible."],
        ["Dataset bias or environment variation", "Collect local hard-negative data and validate separately by lighting, crowding and camera angle."],
        ["Pilot conversion risk", "Start with narrow measurable KPIs: response time, review-time reduction and alert precision."],
    ]
    t = Table(risks, colWidths=[2.5 * inch, 4.4 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(BRAND["midnight"])),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.12 * inch))
    story.append(Paragraph("Conclusion", st["h1"]))
    story.append(Paragraph("EyeSpot is positioned as a practical, grant-suitable MVP because it addresses a clear public and enterprise safety problem, uses existing infrastructure, has a working software foundation and can be validated through measurable pilots. Grant support should be used to convert the prototype into a customer-validated product with clear commercial and social impact.", st["body"]))
    doc.build(story)
    return out


def create_one_pager_pdf(one_page_png):
    out = BASE / "02_EyeSpot_One_Page_Grant_Summary.pdf"
    Image.open(one_page_png).convert("RGB").save(out, "PDF", resolution=300.0)
    return out


def create_form_answers():
    md = BASE / "00_iHub_Form_Answers_FINAL.md"
    txt = BASE / "00_iHub_Form_Answers_FINAL.txt"
    docx_path = BASE / "00_iHub_Form_Answers_FINAL.docx"
    pdf_path = BASE / "00_iHub_Form_Answers_FINAL.pdf"

    lines = ["# iHub Form Answers - EyeSpot Video Analytics", "", "Copy these answers into the portal fields. The wording is grant-focused and aligned to the current MVP stage.", ""]
    for title, answer in FORM_ANSWERS:
        lines.extend([f"## {title}", "", answer, ""])
    md.write_text("\n".join(lines), encoding="utf-8")
    txt.write_text("\n".join(line.replace("# ", "").replace("## ", "") for line in lines), encoding="utf-8")

    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = DocxInches(0.6)
    sec.bottom_margin = DocxInches(0.6)
    sec.left_margin = DocxInches(0.7)
    sec.right_margin = DocxInches(0.7)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("iHub Form Answers - EyeSpot Video Analytics")
    run.bold = True
    run.font.size = DocxPt(18)
    doc.add_paragraph("Use these answers directly in the portal. Edit only personal/company details if needed.")
    for title, answer in FORM_ANSWERS:
        doc.add_heading(title, level=2)
        doc.add_paragraph(answer)
    doc.save(docx_path)

    st = pdf_styles()
    pdf = SimpleDocTemplate(str(pdf_path), pagesize=A4, rightMargin=0.55 * inch, leftMargin=0.55 * inch, topMargin=0.55 * inch, bottomMargin=0.5 * inch)
    story = [Paragraph("iHub Form Answers - EyeSpot Video Analytics", st["cover_title"]), Spacer(1, 0.12 * inch)]
    for title, answer in FORM_ANSWERS:
        story.append(Paragraph(title, st["h1"]))
        story.append(Paragraph(answer, st["body"]))
    pdf.build(story)
    return md, txt, docx_path, pdf_path


def create_dpr_docx(poster_path):
    out = BASE / "03_EyeSpot_Grant_Proposal_DPR.docx"
    doc = Document()
    for section in doc.sections:
        section.top_margin = DocxInches(0.6)
        section.bottom_margin = DocxInches(0.6)
        section.left_margin = DocxInches(0.7)
        section.right_margin = DocxInches(0.7)
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("EyeSpot Video Analytics\nGrant Proposal / Detailed Project Report")
    run.bold = True
    run.font.size = DocxPt(18)
    subtitle = doc.add_paragraph("AI CCTV analytics for proactive retail security, enterprise safety and public infrastructure monitoring")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_picture(str(poster_path), width=DocxInches(6.4))
    meta = doc.add_table(rows=5, cols=2)
    meta.style = "Table Grid"
    values = [
        ("Application Stage", "Prototype / Minimum Viable Product (MVP)"),
        ("Recommended Program Fit", "Startup Srujan Seed Support (S4) / PoC-to-market validation"),
        ("Recommended Grant Ask", "INR 10 lakhs, adjustable to portal limits"),
        ("Support Type", "B2B, B2G, optional B2B2C/channel partner route"),
        ("Prepared On", TODAY),
    ]
    for row, (a, b) in zip(meta.rows, values):
        row.cells[0].text = a
        row.cells[1].text = b
    doc.add_page_break()
    for title, bullets in SECTIONS:
        doc.add_heading(title, level=1)
        for bullet in bullets:
            doc.add_paragraph(bullet, style="List Bullet")
    doc.add_heading("Risk Mitigation", level=1)
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "Risk"
    table.rows[0].cells[1].text = "Mitigation"
    risks = [
        ("False positives in sensitive security use cases", "Use multi-signal scoring, human review and conservative alert thresholds."),
        ("Customer privacy concerns", "Prefer edge/on-prem inference and store only evidence frames/events where possible."),
        ("Dataset bias or environment variation", "Collect local hard-negative data and validate separately by lighting, crowding and camera angle."),
        ("Pilot conversion risk", "Start with narrow measurable KPIs: response time, review-time reduction and alert precision."),
    ]
    for a, b in risks:
        row = table.add_row()
        row.cells[0].text = a
        row.cells[1].text = b
    doc.add_heading("Conclusion", level=1)
    doc.add_paragraph("EyeSpot is positioned as a practical, grant-suitable MVP because it addresses a clear public and enterprise safety problem, uses existing infrastructure, has a working software foundation and can be validated through measurable pilots.")
    doc.save(out)
    return out


def create_technical_pdf(poster_path):
    out = BASE / "04_EyeSpot_Technical_Architecture_Note.pdf"
    st = pdf_styles()
    doc = SimpleDocTemplate(str(out), pagesize=A4, rightMargin=0.55 * inch, leftMargin=0.55 * inch, topMargin=0.55 * inch, bottomMargin=0.5 * inch)
    story = [Paragraph("EyeSpot Technical Architecture Note", st["cover_title"]), Paragraph("Prototype architecture, data flow, validation and production plan", st["cover_sub"]), Spacer(1, 0.1 * inch)]
    story.append(RLImage(str(poster_path), width=6.9 * inch, height=3.88 * inch))
    story.append(PageBreak())
    tech_sections = [
        ("System Flow", ["CCTV/IP Camera -> RTSP ingestion -> frame sampling -> AI inference -> tracker mapping -> behavior scoring -> alert event -> dashboard/WebSocket/API -> human review."]),
        ("Core Services", ["Camera ingestion and stream health monitoring", "Detection worker using optimized AI models", "Behavior engine for temporal evidence fusion", "Alert/event persistence with severity and evidence", "Dashboard APIs for monitoring, reports and review queues"]),
        ("AI Modules", ["Shoplifting and concealment behavior", "Weapon/high-risk object detection", "Crowd, queue and zone occupancy", "Staff absence and policy compliance", "Custom models for customer-specific environments"]),
        ("Privacy And Governance", ["Use existing cameras without unnecessary hardware replacement", "Prefer edge/on-prem inference for sensitive locations", "Store only alert metadata and evidence frames where possible", "Require human review for sensitive enforcement decisions"]),
        ("Pilot Success Metrics", ["p50/p95 alert latency", "false positives per camera-hour", "operator review time saved", "event-level precision on adjudicated clips", "pilot-to-paid conversion readiness"]),
    ]
    for title, bullets in tech_sections:
        story.append(Paragraph(title, st["h1"]))
        for b in bullets:
            story.append(Paragraph(f"- {b}", st["body"]))
    doc.build(story)
    return out


def create_budget_xlsx():
    out = BASE / "05_EyeSpot_Grant_Budget_and_Milestones.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Grant Budget"
    rows = [
        ["Budget Head", "Amount INR", "Justification", "Expected Output"],
        ["Dataset expansion and annotation", 200000, "Retail/shoplifting, weapon and hard-negative behavior clips", "Improved training/validation set"],
        ["GPU/edge pilot infrastructure", 250000, "Pilot compute, storage and deployment environment", "Pilot-ready inference setup"],
        ["Model validation and QA", 150000, "Benchmarking, false-positive tuning and test reports", "Validation report and improved confidence thresholds"],
        ["Pilot deployment and integration", 150000, "Camera integration, site setup and pilot reporting", "1-3 pilot deployments"],
        ["Cybersecurity, IP and legal", 100000, "Policies, agreements, IP/trademark/patent consultation", "Compliance and IP readiness"],
        ["Product documentation and GTM", 150000, "Pitch material, onboarding, demo video and sales assets", "Customer-ready sales kit"],
        ["Total", 1000000, "Recommended grant ask, adjustable to portal limits", "Product-market validation plan"],
    ]
    for r in rows:
        ws.append(r)
    header_fill = PatternFill("solid", fgColor="0F172A")
    header_font = Font(color="FFFFFF", bold=True)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        row[1].number_format = '#,##0'
    for idx, width in enumerate([34, 14, 58, 34], start=1):
        ws.column_dimensions[get_column_letter(idx)].width = width

    ms = wb.create_sheet("12 Month Milestones")
    ms_rows = [
        ["Month", "Milestone", "Deliverable"],
        ["1-2", "MVP hardening and pilot planning", "Stable deployment package, data plan, success metrics"],
        ["3-5", "Pilot deployment", "Configured cameras, alert workflow and pilot report"],
        ["6-8", "Productization", "Improved dashboard, integrations and validation report"],
        ["9-12", "Commercial readiness", "Paid conversion proposal, pricing sheet, investor/customer deck"],
    ]
    for r in ms_rows:
        ms.append(r)
    for cell in ms[1]:
        cell.fill = header_fill
        cell.font = header_font
    for idx, width in enumerate([14, 38, 64], start=1):
        ms.column_dimensions[get_column_letter(idx)].width = width
    for row in ms.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(out)
    return out


def create_pitch_deck():
    out = BASE / "06_EyeSpot_iHub_Grant_Pitch_Deck.pptx"
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    for idx, (title, subtitle, bullets, image_path) in enumerate(SLIDES, start=1):
        slide = prs.slides.add_slide(blank)
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(248, 250, 252)
        accent = slide.shapes.add_shape(1, 0, 0, Inches(13.333), Inches(0.18))
        accent.fill.solid()
        accent.fill.fore_color.rgb = RGBColor(37, 99, 235)
        accent.line.fill.background()
        if image_path and image_path.exists():
            try:
                slide.shapes.add_picture(str(image_path), Inches(7.25), Inches(0.78), width=Inches(5.55), height=Inches(5.25))
            except Exception:
                pass
        panel = slide.shapes.add_shape(1, Inches(0.55), Inches(0.7), Inches(6.25), Inches(5.85))
        panel.fill.solid()
        panel.fill.fore_color.rgb = RGBColor(255, 255, 255)
        panel.line.color.rgb = RGBColor(226, 232, 240)
        tf = panel.text_frame
        tf.clear()
        tf.margin_left = Inches(0.35)
        tf.margin_right = Inches(0.32)
        tf.margin_top = Inches(0.25)
        tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
        p = tf.paragraphs[0]
        p.text = title
        p.font.bold = True
        p.font.size = Pt(31)
        p.font.color.rgb = RGBColor(15, 23, 42)
        p = tf.add_paragraph()
        p.text = subtitle
        p.font.size = Pt(15)
        p.font.color.rgb = RGBColor(37, 99, 235)
        p.space_after = Pt(12)
        for b in bullets:
            p = tf.add_paragraph()
            p.text = b
            p.level = 0
            p.font.size = Pt(17)
            p.font.color.rgb = RGBColor(51, 65, 85)
            p.space_after = Pt(9)
        footer = slide.shapes.add_textbox(Inches(0.6), Inches(6.93), Inches(12.2), Inches(0.3))
        ft = footer.text_frame
        ft.text = f"EyeSpot Video Analytics | i-Hub Grant Pitch | {idx}/{len(SLIDES)}"
        ft.paragraphs[0].alignment = PP_ALIGN.RIGHT
        ft.paragraphs[0].font.size = Pt(10)
        ft.paragraphs[0].font.color.rgb = RGBColor(100, 116, 139)
    prs.save(out)
    return out


def create_pitch_pdf(poster_path):
    out = BASE / "06_EyeSpot_iHub_Grant_Pitch_Deck.pdf"
    st = pdf_styles()
    doc = SimpleDocTemplate(str(out), pagesize=landscape(A4), rightMargin=0.4 * inch, leftMargin=0.4 * inch, topMargin=0.35 * inch, bottomMargin=0.35 * inch)
    story = []
    for idx, (title, subtitle, bullets, image_path) in enumerate(SLIDES, start=1):
        story.append(Paragraph(title, st["cover_title"]))
        story.append(Paragraph(subtitle, st["cover_sub"]))
        data = [[Paragraph(f"- {b}", st["body"])] for b in bullets]
        table = Table(data, colWidths=[5.25 * inch])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
            ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#e2e8f0")),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))
        if idx == 1:
            story.append(RLImage(str(poster_path), width=5.2 * inch, height=2.93 * inch))
            story.append(Spacer(1, 0.08 * inch))
        story.append(table)
        if image_path and image_path.exists() and idx != 1:
            story.append(Spacer(1, 0.1 * inch))
            story.append(RLImage(str(image_path), width=4.75 * inch, height=2.8 * inch))
        if idx != len(SLIDES):
            story.append(PageBreak())
    doc.build(story)
    return out


def create_readme(files):
    out = BASE / "README_UPLOAD_FIRST.md"
    lines = [
        "# EyeSpot Grant-Ready Upload Package",
        "",
        "Use this package for the i-Hub profile / Startup Srujan application. The files are ordered by upload priority.",
        "",
        "## Best Upload Order",
        "",
        "1. Copy portal answers from `00_iHub_Form_Answers_FINAL.md`.",
        "2. Upload prototype image: `01_EyeSpot_Grant_Prototype_Poster.png`.",
        "3. Upload one-page summary: `02_EyeSpot_One_Page_Grant_Summary.pdf`.",
        "4. Upload main detailed project report: `03_EyeSpot_Grant_Proposal_DPR.pdf`.",
        "5. Upload pitch deck: `06_EyeSpot_iHub_Grant_Pitch_Deck.pdf`.",
        "6. Keep editable versions `.docx`, `.pptx` and `.xlsx` for later changes.",
        "",
        "## Portal Choices",
        "",
        "- Stage: Prototype/Minimum Viable Product (MVP) / Validation.",
        "- Domain: Artificial Intelligence, Machine Learning, Computer Vision, Safety and Security, Retail Tech.",
        "- Support type: B2B and B2G. Add B2B2C only for channel/integrator marketplace route.",
        "- Recommended grant ask: INR 10 lakhs, adjustable to portal limit.",
        "",
        "## Official i-Hub Alignment",
        "",
        "- i-Hub describes Startup Srujan Seed Support (S4) as support for moving PoC to Product/Market stage.",
        "- Public i-Hub pages mention S4 grants in the approximate INR 2.5-10 lakh range.",
        "- This package positions EyeSpot as an MVP/validation-stage AI product ready for pilots.",
        "",
        "## Generated Files",
        "",
    ]
    for f in files:
        lines.append(f"- `{f.name}` ({f.stat().st_size / (1024 * 1024):.2f} MB)")
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main():
    poster = create_prototype_poster()
    one_png = create_one_page_png()
    outputs = []
    outputs.extend(create_form_answers())
    outputs.append(poster)
    outputs.append(one_png)
    outputs.append(create_one_pager_pdf(one_png))
    outputs.append(create_grant_proposal_pdf(poster))
    outputs.append(create_dpr_docx(poster))
    outputs.append(create_technical_pdf(poster))
    outputs.append(create_budget_xlsx())
    pptx = create_pitch_deck()
    outputs.append(pptx)
    outputs.append(create_pitch_pdf(poster))
    readme = create_readme(outputs)
    outputs.insert(0, readme)
    for path in outputs:
        print(f"{path.name}: {path.stat().st_size / (1024 * 1024):.2f} MB")


if __name__ == "__main__":
    main()
