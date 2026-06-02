from pathlib import Path
from copy import deepcopy

from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
TEMPLATE = Path("C:/Users/vrajr/Downloads/Pitch Deck_Name of Statup_Application to iHub.pptx")
MEDIA = ROOT / "portfolio_site" / "public" / "project-media"
DETECT = ROOT / "detect" / "shoplifting_allclasses"
VAL = ROOT / "detect" / "val10"
ASSETS = BASE / "assets"
ASSETS.mkdir(exist_ok=True)

NAVY = "#07111f"
INK = "#111827"
SLATE = "#334155"
MUTED = "#64748b"
BLUE = "#2563eb"
CYAN = "#22d3ee"
GREEN = "#16a34a"
AMBER = "#f59e0b"
RED = "#dc2626"
PURPLE = "#7c3aed"
SOFT = "#f8fafc"
LINE = "#dbeafe"


def font(size=40, bold=False):
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


F = {
    "display": font(70, True),
    "h1": font(44, True),
    "h2": font(30, True),
    "h3": font(23, True),
    "body": font(22),
    "body_b": font(22, True),
    "small": font(16),
    "small_b": font(16, True),
    "tiny": font(12),
}


def rgb(hex_value):
    hex_value = hex_value.strip("#")
    return RGBColor(int(hex_value[0:2], 16), int(hex_value[2:4], 16), int(hex_value[4:6], 16))


def crop_fill(path, size):
    img = Image.open(path).convert("RGB")
    tw, th = size
    scale = max(tw / img.width, th / img.height)
    resized = img.resize((int(img.width * scale), int(img.height * scale)), Image.Resampling.LANCZOS)
    x = (resized.width - tw) // 2
    y = (resized.height - th) // 2
    return resized.crop((x, y, x + tw, y + th))


def detection_path():
    for path in [DETECT / "val_batch1_pred.jpg", DETECT / "val_batch0_pred.jpg", VAL / "val_batch0_pred.jpg"]:
        if path.exists():
            return path
    return MEDIA / "hero-detection.jpg"


def wrap(draw, text, font_obj, width):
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
    return lines


def draw_text(draw, xy, text, font_obj, fill, width=None, line_gap=7):
    x, y = xy
    lines = wrap(draw, text, font_obj, width) if width else text.splitlines()
    for line in lines:
        draw.text((x, y), line, font=font_obj, fill=fill)
        y += font_obj.size + line_gap
    return y


def rounded(draw, box, fill, outline=None, radius=24, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def paste_round(base, image, box, radius=28):
    x1, y1, x2, y2 = box
    image = image.resize((x2 - x1, y2 - y1), Image.Resampling.LANCZOS)
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, image.width, image.height), radius=radius, fill=255)
    base.paste(image, (x1, y1), mask)


def bullet(draw, x, y, text, width, color=SLATE):
    draw.ellipse((x, y + 8, x + 13, y + 21), fill=BLUE)
    return draw_text(draw, (x + 28, y), text, F["body"], color, width=width, line_gap=6) + 8


def dashboard_mockup(width=1600, height=900):
    img = Image.new("RGB", (width, height), NAVY)
    d = ImageDraw.Draw(img)
    rounded(d, (0, 0, width - 1, height - 1), NAVY, outline="#1e293b", radius=34, width=3)
    d.rectangle((0, 0, 110, height), fill="#0b1220")
    for i, y in enumerate([95, 185, 275, 365, 455]):
        rounded(d, (30, y, 80, y + 50), BLUE if i == 1 else "#334155", radius=13)
    d.text((150, 65), "EyeSpot Command Center", font=font(34, True), fill="white")
    d.text((150, 108), "Retail security | Live monitoring | AI alerts", font=font(18), fill="#94a3b8")
    metrics = [("24", "Live Cameras"), ("03", "Critical Alerts"), ("1.2s", "Avg Alert Latency"), ("94%", "Verified Events")]
    x = 150
    for number, label in metrics:
        rounded(d, (x, 160, x + 260, 265), "#111827", outline="#1e293b", radius=18)
        d.text((x + 26, 178), number, font=font(38, True), fill="#67e8f9")
        d.text((x + 26, 225), label, font=font(16), fill="#cbd5e1")
        x += 285
    rounded(d, (150, 305, 960, 805), "#0b1220", outline="#38bdf8", radius=24, width=3)
    d.text((185, 335), "Camera 04 | High-value aisle", font=font(20, True), fill="white")
    feed = crop_fill(detection_path(), (715, 345))
    paste_round(img, feed, (185, 380, 900, 725), radius=16)
    rounded(d, (185, 745, 900, 780), "#7f1d1d", radius=10)
    d.text((213, 752), "CRITICAL: suspicious concealment pattern detected", font=font(15, True), fill="#fee2e2")
    rounded(d, (995, 305, width - 55, 805), SOFT, radius=24)
    d.text((1035, 345), "Alert Review", font=font(26, True), fill=INK)
    alerts = [("Critical", "Concealment pattern", RED), ("Warning", "Queue threshold crossed", AMBER), ("Info", "Staff returned to register", GREEN)]
    y = 420
    for title, desc, color in alerts:
        rounded(d, (1035, y, width - 100, y + 70), "white", outline="#e2e8f0", radius=14)
        d.ellipse((1062, y + 23, 1088, y + 49), fill=color)
        d.text((1115, y + 13), title, font=font(17, True), fill=INK)
        d.text((1115, y + 40), desc, font=font(13), fill=SLATE)
        y += 86
    d.text((1035, 690), "Daily evidence queue", font=font(14, True), fill=INK)
    for i, bar in enumerate([46, 31, 66, 48, 88, 58]):
        x1 = 1035 + i * 50
        d.rounded_rectangle((x1, 770 - bar, x1 + 28, 770), radius=8, fill=CYAN if i == 4 else BLUE)
    return img


def create_architecture_image():
    out = ASSETS / "prototype_architecture.png"
    img = Image.new("RGB", (1500, 520), "white")
    d = ImageDraw.Draw(img)
    d.text((55, 40), "EyeSpot Prototype Architecture", font=F["h1"], fill=INK)
    steps = [
        ("Existing CCTV", "RTSP/IP feeds"),
        ("AI Inference", "YOLO + tracking"),
        ("Behavior Fusion", "zones + timeline"),
        ("Evidence Store", "alerts + frames"),
        ("Dashboard", "review + action"),
    ]
    x = 55
    for idx, (head, sub) in enumerate(steps):
        rounded(d, (x, 180, x + 245, 340), "#eff6ff", outline="#bfdbfe", radius=22, width=3)
        d.text((x + 24, 220), head, font=F["h3"], fill=INK)
        d.text((x + 24, 265), sub, font=F["body"], fill=SLATE)
        if idx < len(steps) - 1:
            d.line((x + 260, 260, x + 315, 260), fill=BLUE, width=7)
            d.polygon([(x + 325, 260), (x + 295, 240), (x + 295, 280)], fill=BLUE)
        x += 315
    d.text((55, 420), "Privacy-first deployment: edge/on-prem inference preferred; raw video movement minimized.", font=F["body_b"], fill=BLUE)
    img.save(out, optimize=True)
    return out


def create_market_image():
    out = ASSETS / "market_opportunity.png"
    img = Image.new("RGB", (1450, 520), "white")
    d = ImageDraw.Draw(img)
    d.text((45, 35), "Market Opportunity", font=F["h1"], fill=INK)
    items = [
        ("TAM", "Physical security + video analytics", "Large global security spend", BLUE),
        ("SAM", "Retail, malls, warehouses, campuses", "CCTV-heavy sites needing real-time alerts", GREEN),
        ("SOM", "Gujarat-first pilots", "1-3 pilots -> paid subscriptions", AMBER),
    ]
    x = 55
    for title, head, sub, color in items:
        rounded(d, (x, 150, x + 405, 400), "#f8fafc", outline="#e2e8f0", radius=28, width=2)
        d.ellipse((x + 35, 188, x + 95, 248), fill=color)
        d.text((x + 125, 190), title, font=F["h2"], fill=INK)
        draw_text(d, (x + 35, 275), head, F["body_b"], SLATE, width=330, line_gap=5)
        draw_text(d, (x + 35, 340), sub, F["small"], MUTED, width=330, line_gap=4)
        x += 455
    img.save(out, optimize=True)
    return out


def create_bmc_image():
    out = ASSETS / "business_model_canvas.png"
    img = Image.new("RGB", (1600, 900), "white")
    d = ImageDraw.Draw(img)
    d.text((50, 35), "Business Model Canvas - EyeSpot", font=F["h1"], fill=INK)
    boxes = [
        ("Key Partners", 50, 130, 310, 420, ["CCTV installers", "Retail associations", "i-Hub mentors", "Cloud/edge hardware partners"]),
        ("Key Activities", 330, 130, 610, 300, ["AI model validation", "Pilot deployment", "Dashboard/product hardening"]),
        ("Value Proposition", 630, 130, 970, 610, ["Turn existing CCTV into real-time AI security", "Detect shoplifting, weapons, crowding and staff risks", "Reduce manual review and response delay"]),
        ("Customer Relationships", 990, 130, 1270, 300, ["Pilot onboarding", "Support SLA", "Security manager training"]),
        ("Customer Segments", 1290, 130, 1550, 610, ["Retail chains", "Malls/campuses", "Warehouses/factories", "Government/public safety"]),
        ("Key Resources", 330, 320, 610, 610, ["AI models", "Backend + dashboard", "Detection datasets", "Deployment playbook"]),
        ("Channels", 990, 320, 1270, 610, ["Direct B2B sales", "System integrators", "Government pilots", "i-Hub network"]),
        ("Cost Structure", 50, 640, 790, 835, ["Dataset annotation", "GPU/edge compute", "Pilot integration", "Security/IP/legal", "Product support"]),
        ("Revenue Streams", 810, 640, 1550, 835, ["Paid pilots", "Monthly per-camera subscription", "Enterprise on-prem/API contracts", "Custom model training"]),
    ]
    for title, x1, y1, x2, y2, bullets in boxes:
        rounded(d, (x1, y1, x2, y2), "#f8fafc", outline="#dbeafe", radius=18, width=2)
        d.text((x1 + 18, y1 + 18), title, font=F["small_b"], fill=BLUE)
        y = y1 + 58
        for b in bullets:
            d.ellipse((x1 + 22, y + 7, x1 + 32, y + 17), fill=BLUE)
            y = draw_text(d, (x1 + 42, y), b, F["small"], SLATE, width=(x2 - x1 - 65), line_gap=3) + 5
    img.save(out, optimize=True)
    return out


def create_competitor_image():
    out = ASSETS / "competitor_matrix.png"
    img = Image.new("RGB", (1500, 640), "white")
    d = ImageDraw.Draw(img)
    d.text((50, 35), "Competitive Advantage", font=F["h1"], fill=INK)
    headers = ["Capability", "Traditional CCTV/VMS", "Narrow AI Tools", "EyeSpot"]
    rows = [
        ["Uses existing cameras", "Partial", "Yes", "Yes"],
        ["Real-time behavior alerts", "Limited", "Niche", "Multi-module"],
        ["Timeline evidence", "Weak", "Partial", "Core USP"],
        ["Retail + safety + compliance", "Fragmented", "Limited", "Unified"],
        ["Edge/on-prem privacy", "Varies", "Varies", "Designed-in"],
    ]
    col_w = [360, 350, 310, 310]
    x0, y0 = 55, 130
    x = x0
    for i, h in enumerate(headers):
        rounded(d, (x, y0, x + col_w[i], y0 + 60), INK if i != 3 else BLUE, radius=14)
        d.text((x + 18, y0 + 18), h, font=F["small_b"], fill="white")
        x += col_w[i] + 12
    y = y0 + 75
    for row in rows:
        x = x0
        for i, val in enumerate(row):
            rounded(d, (x, y, x + col_w[i], y + 70), "#eff6ff" if i == 3 else "#f8fafc", outline="#e2e8f0", radius=12)
            draw_text(d, (x + 18, y + 20), val, F["small_b"] if i in [0, 3] else F["small"], BLUE if i == 3 else SLATE, width=col_w[i] - 34)
            x += col_w[i] + 12
        y += 82
    img.save(out, optimize=True)
    return out


def create_budget_image():
    out = ASSETS / "budget_plan.png"
    img = Image.new("RGB", (1500, 760), "white")
    d = ImageDraw.Draw(img)
    d.text((50, 35), "Budget Plan - Recommended Grant Ask INR 10 Lakhs", font=F["h2"], fill=INK)
    items = [
        ("Dataset expansion + annotation", 200000, BLUE),
        ("GPU / edge pilot infrastructure", 250000, GREEN),
        ("Model validation + QA", 150000, AMBER),
        ("Pilot deployment + integration", 150000, PURPLE),
        ("Cybersecurity, IP + legal", 100000, RED),
        ("Product docs + go-to-market", 150000, CYAN),
    ]
    y = 145
    for label, amount, color in items:
        d.text((65, y), label, font=F["body_b"], fill=INK)
        rounded(d, (520, y + 4, 1180, y + 38), "#e2e8f0", radius=16)
        rounded(d, (520, y + 4, 520 + int(660 * amount / 250000), y + 38), color, radius=16)
        d.text((1225, y), f"INR {amount//100000}.{(amount%100000)//10000}L" if amount % 100000 else f"INR {amount//100000}L", font=F["body_b"], fill=SLATE)
        y += 82
    rounded(d, (65, 655, 1435, 715), INK, radius=18)
    d.text((95, 672), "Expected output: 1-3 validated pilots, improved model reliability, customer-ready product package and first paid conversion path.", font=F["small_b"], fill="#e2e8f0")
    img.save(out, optimize=True)
    return out


def create_prototype_info_image():
    out = BASE / "EyeSpot_Prototype_Info_Image.png"
    img = Image.new("RGB", (2200, 1400), SOFT)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 2200, 260), fill=NAVY)
    d.text((95, 62), "EyeSpot Prototype Information", font=font(70, True), fill="white")
    d.text((100, 155), "AI CCTV analytics MVP for real-time security alerts and evidence review", font=font(34), fill="#bae6fd")
    mock = dashboard_mockup(1320, 780)
    paste_round(img, mock, (95, 345, 1415, 1125), radius=42)
    rounded(d, (1485, 345, 2105, 1125), "white", outline="#dbeafe", radius=36, width=3)
    d.text((1535, 395), "Prototype Status", font=font(38, True), fill=INK)
    info = [
        ("Stage", "MVP / Validation"),
        ("Input", "Existing CCTV / RTSP camera feeds"),
        ("AI Core", "YOLO detection + tracking + behavior rules"),
        ("Output", "Real-time alerts, evidence frames, review dashboard"),
        ("Use Cases", "Shoplifting, weapons, crowding, staff absence, zones"),
        ("Grant Goal", "Pilot deployment + product-market validation"),
    ]
    y = 470
    for k, v in info:
        d.text((1535, y), k, font=font(22, True), fill=BLUE)
        y = draw_text(d, (1535, y + 32), v, font(24), SLATE, width=500, line_gap=5) + 20
    rounded(d, (95, 1200, 2105, 1325), "#eff6ff", outline="#bfdbfe", radius=26, width=2)
    d.text((135, 1232), "Architecture:", font=font(28, True), fill=INK)
    d.text((340, 1234), "Existing CCTV -> AI Inference -> Behavior Fusion -> Evidence Store -> Dashboard Review", font=font(27), fill=SLATE)
    img.save(out, optimize=True)
    Image.open(out).convert("RGB").save(BASE / "EyeSpot_Prototype_Info_Image.pdf", "PDF", resolution=200.0)
    return out


def remove_shape(shape):
    element = shape._element
    element.getparent().remove(element)


def clear_placeholder_shapes(slide):
    for shape in list(slide.shapes):
        if getattr(shape, "has_text_frame", False) and shape.has_text_frame:
            txt = shape.text.strip()
            if any(marker in txt for marker in ["<<mention", "What is the problem", "Explain why", "Give a brief", "What characteristics", "Define the core", "How do the current", "Minimum one recommendation", "How do you make money", "Add properly filled"]):
                remove_shape(shape)
        # Remove BMC placeholder image on slide 11 only by size/position handled separately.


def set_title(slide, title):
    if slide.shapes and getattr(slide.shapes[0], "has_text_frame", False):
        slide.shapes[0].text = title
        tf = slide.shapes[0].text_frame
        for p in tf.paragraphs:
            for run in p.runs:
                run.font.name = "Lato Black"
                run.font.size = Pt(32)
                run.font.bold = True
                run.font.color.rgb = rgb(INK)


def add_textbox(slide, x, y, w, h, text_value, size=20, bold=False, color=SLATE, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.clear()
    p = tf.paragraphs[0]
    p.text = text_value
    p.alignment = align
    for run in p.runs:
        run.font.name = "Lato"
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = rgb(color)
    return box


def add_bullets(slide, x, y, w, h, title, bullets, title_color=BLUE):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.clear()
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Lato"
    p.font.bold = True
    p.font.size = Pt(20)
    p.font.color.rgb = rgb(title_color)
    for item in bullets:
        p = tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.name = "Lato"
        p.font.size = Pt(15)
        p.font.color.rgb = rgb(SLATE)
        p.space_after = Pt(7)
    return box


def add_image(slide, path, x, y, w, h):
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_table_like(slide, x, y, w, h, rows, col_widths):
    img = Image.new("RGB", (1500, 650), "white")
    d = ImageDraw.Draw(img)
    total = sum(col_widths)
    scale = 1400 / total
    sx = 50
    sy = 50
    rh = 80
    for r_idx, row in enumerate(rows):
        cx = sx
        for c_idx, val in enumerate(row):
            cw = int(col_widths[c_idx] * scale)
            fill = INK if r_idx == 0 else ("#eff6ff" if c_idx == len(row)-1 else "#f8fafc")
            outline = "#dbeafe"
            rounded(d, (cx, sy + r_idx * rh, cx + cw - 8, sy + r_idx * rh + rh - 8), fill, outline=outline, radius=10)
            tcolor = "white" if r_idx == 0 else (BLUE if c_idx == len(row)-1 else SLATE)
            draw_text(d, (cx + 14, sy + r_idx * rh + 18), val, F["small_b"] if r_idx == 0 or c_idx == 0 else F["small"], tcolor, width=cw - 36, line_gap=3)
            cx += cw
    out = ASSETS / "table_temp.png"
    img.save(out, optimize=True)
    add_image(slide, out, x, y, w, h)


def build_deck():
    architecture = create_architecture_image()
    market = create_market_image()
    bmc = create_bmc_image()
    competitor = create_competitor_image()
    budget = create_budget_image()
    prototype_info = create_prototype_info_image()
    product_mock = ASSETS / "product_mockup.png"
    dashboard_mockup(1600, 900).save(product_mock, optimize=True)

    prs = Presentation(str(TEMPLATE))
    # Slide 1
    s = prs.slides[0]
    set_title(s, "Application to i-Hub")
    s.shapes[1].text = (
        "Startup/ Project / Team Name: EyeSpot Video Analytics\n\n"
        "Applicant/Founder Name: Vraj Patel\n"
        "Mobile No: [Add your mobile number]\n"
        "Email Id: [Add your email id]\n"
        "Website: [Add website/demo link if available]\n\n"
        "Domain: Artificial Intelligence, Computer Vision, Safety & Security\n"
        "Stage: Validation / Minimum Viable Product (MVP)"
    )
    for p in s.shapes[1].text_frame.paragraphs:
        for r in p.runs:
            r.font.name = "Lato"
            r.font.size = Pt(18)
            r.font.color.rgb = rgb(SLATE)

    slide_content = {
        1: ("Elevator Pitch (Not more than 50-70 words)", "EyeSpot helps retailers, campuses and public facilities prevent losses and safety incidents by turning their existing CCTV cameras into real-time AI alert systems. The platform detects suspicious behavior, weapons, crowding and staff-compliance risks through computer vision, tracking and behavior scoring, without forcing customers to replace their current camera hardware."),
        2: ("Problem", [
            "Most CCTV systems only record incidents after they happen; they do not prevent loss or danger in real time.",
            "Human operators cannot reliably monitor many live camera feeds for long periods.",
            "Retailers face shoplifting/shrinkage, malls face crowd risks, and warehouses/campuses face compliance and safety violations.",
            "Current motion/object alerts create noise because they often lack behavior context and evidence history.",
        ]),
        3: ("Solution", [
            "EyeSpot connects to existing RTSP/IP camera feeds and processes video using AI detection, tracking and zone-based behavior logic.",
            "The system creates real-time alerts with severity, timestamp, camera location and evidence frames.",
            "A web dashboard allows operators to view alerts, review evidence, acknowledge incidents and improve future model performance.",
            "Deployment can be edge/on-premise for privacy and lower bandwidth usage.",
        ]),
        5: ("Unique Selling Proposition", [
            "Timeline-based behavior intelligence: alerts are based on sustained evidence, not a single-frame trigger.",
            "Camera-agnostic deployment: works with existing CCTV/IP cameras.",
            "Multi-module platform: shoplifting, weapons, queue/crowd, zone and staff-compliance intelligence.",
            "Privacy-first architecture: edge/on-premise deployment can reduce raw video movement.",
            "Human review loop: safer validation for sensitive security decisions.",
        ]),
        8: ("Recommendation from Industry / Academia Expert", [
            "Recommended expert profile: retail loss-prevention manager, CCTV/security integrator, computer-vision faculty member, or public-safety operations expert.",
            "Suggested recommendation statement: EyeSpot addresses a practical security gap by upgrading existing CCTV into proactive AI alerts. The prototype has strong potential for pilot validation in retail, campus and public-safety environments.",
            "Action required before final submission: attach one signed recommendation letter or email from a relevant expert, as requested by iHub.",
        ]),
        11: ("Your expectations from i-Hub", [
            "Grant support of up to INR 10 lakhs for prototype-to-market validation.",
            "Introductions to retail chains, malls, campuses, warehouses and government/public safety pilot sites.",
            "Mentorship for AI model validation, cybersecurity, IP, pricing, enterprise sales and compliance.",
            "Access to startup review panels, demo opportunities, industry mentors and ecosystem partners.",
            "Support in converting MVP into a pilot-ready and customer-ready product.",
        ]),
        12: ("Team", [
            "Vraj Patel - Founder / Product & Technology Lead. Responsible for AI vision pipeline, backend, frontend dashboard and product execution.",
            "Current build includes FastAPI backend, React dashboard, camera/alert workflows and detection outputs.",
            "To be onboarded through iHub network: computer-vision mentor, retail security advisor, business development mentor and deployment partner.",
        ]),
    }
    for idx, payload in slide_content.items():
        s = prs.slides[idx]
        clear_placeholder_shapes(s)
        set_title(s, payload[0])
        if isinstance(payload[1], str):
            add_textbox(s, 0.78, 1.62, 10.7, 2.0, payload[1], size=21, color=SLATE)
        else:
            add_bullets(s, 0.78, 1.35, 10.7, 4.7, "", payload[1])

    # Slide 5 Product
    s = prs.slides[4]
    clear_placeholder_shapes(s)
    set_title(s, "Product")
    add_textbox(s, 0.72, 1.18, 10.3, 0.45, "EyeSpot is an AI video analytics platform that upgrades existing CCTV networks into real-time security and operations intelligence.", size=17, color=SLATE)
    add_image(s, product_mock, 0.78, 1.78, 6.95, 3.95)
    add_bullets(s, 8.0, 1.78, 3.35, 3.95, "Key Features", [
        "Live AI detection dashboard",
        "Evidence-based alert review",
        "Shoplifting and weapon detection",
        "Queue, crowd and zone intelligence",
        "Staff absence and compliance alerts",
    ])

    # Slide 7 Market
    s = prs.slides[6]
    clear_placeholder_shapes(s)
    set_title(s, "Market Opportunity")
    add_image(s, market, 0.72, 1.25, 10.75, 3.85)
    add_textbox(s, 0.78, 5.25, 10.3, 0.9, "Initial market entry should focus on Gujarat-based retail chains, malls, warehouses, campuses and public-safety facilities where CCTV already exists and pilot success can be measured through response time, review-time savings and alert precision.", size=15, color=SLATE)

    # Slide 8 Competition
    s = prs.slides[7]
    clear_placeholder_shapes(s)
    set_title(s, "Competitors and Competitive Advantage")
    add_image(s, competitor, 0.72, 1.16, 10.75, 4.55)
    add_textbox(s, 0.78, 5.82, 10.4, 0.55, "Competitors include traditional CCTV/VMS providers, narrow AI loss-prevention tools and manual monitoring services. EyeSpot's edge is modular behavior intelligence on existing cameras.", size=14, color=SLATE)

    # Slide 10 Business Model
    s = prs.slides[9]
    clear_placeholder_shapes(s)
    set_title(s, "Business Model")
    rows = [
        ["Revenue Stream", "Pricing / Model", "Customer Value"],
        ["Paid Pilot / PoC", "INR 1.5-2.5L for scoped pilot", "Validate with 5-25 cameras"],
        ["Per-Camera SaaS", "INR 2,000-3,000 / camera / month", "Recurring AI monitoring revenue"],
        ["Enterprise", "Annual on-prem/API/custom contract", "Large sites, privacy and integrations"],
        ["Add-ons", "Custom AI models + support SLA", "Customer-specific detections"],
    ]
    add_table_like(s, 0.76, 1.28, 10.65, 3.9, rows, [330, 360, 360])
    add_textbox(s, 0.82, 5.48, 10.2, 0.75, "Distribution: direct B2B sales, CCTV/security system integrators, iHub ecosystem introductions, and B2G pilot opportunities. Main cash burn: dataset annotation, GPU/edge infrastructure, pilot integration, QA and cybersecurity.", size=14, color=SLATE)

    # Slide 11 BMC
    s = prs.slides[10]
    for sh in list(s.shapes):
        if getattr(sh, "has_text_frame", False) and "Add properly" in sh.text:
            remove_shape(sh)
        elif sh.shape_type == 13 and sh.left < Inches(10):
            remove_shape(sh)
    set_title(s, "Business Model Canvas")
    add_image(s, bmc, 0.55, 0.92, 11.0, 5.95)

    # Slide 14 Budget
    s = prs.slides[13]
    set_title(s, "Budget Plan")
    add_image(s, budget, 0.72, 1.15, 10.8, 4.95)

    # Slide 4 Solution architecture image
    s = prs.slides[3]
    add_image(s, architecture, 0.92, 4.15, 10.1, 1.9)

    # Save
    out = BASE / "EyeSpot_iHub_Template_Format_Pitch_Deck.pptx"
    prs.save(out)
    return out, prototype_info


def create_readme(deck_path, prototype_path):
    out = BASE / "README_USE_THESE_FILES.md"
    out.write_text(
        "\n".join([
            "# EyeSpot iHub Template-Format Final Files",
            "",
            "This package uses the exact 14-slide iHub pitch deck format provided by you.",
            "",
            "Upload/use:",
            f"- Pitch deck PPTX: `{deck_path.name}`",
            f"- Prototype info image: `{prototype_path.name}`",
            "- Prototype info PDF: `EyeSpot_Prototype_Info_Image.pdf`",
            "",
            "Important:",
            "- Fill your real mobile number and email on slide 1 before final submission.",
            "- Add a signed expert recommendation letter/email for slide 9 if the portal requires proof.",
            "- Recommended support selection: B2B and B2G.",
            "- Recommended stage: Validation / Minimum Viable Product (MVP).",
        ]),
        encoding="utf-8",
    )
    return out


def main():
    deck, prototype = build_deck()
    readme = create_readme(deck, prototype)
    pdf = BASE / "EyeSpot_Prototype_Info_Image.pdf"
    for path in [readme, deck, prototype, pdf]:
        print(f"{path.name}: {path.stat().st_size / (1024 * 1024):.2f} MB")


if __name__ == "__main__":
    main()
