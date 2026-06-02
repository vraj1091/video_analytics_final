from pathlib import Path
from datetime import date

from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pptx import Presentation
from pptx.util import Inches


BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
MEDIA = ROOT / "portfolio_site" / "public" / "project-media"
DETECT = ROOT / "detect" / "shoplifting_allclasses"
VAL = ROOT / "detect" / "val10"
SLIDE_DIR = BASE / "_slide_art"
SLIDE_DIR.mkdir(exist_ok=True)

W, H = 1920, 1080
POSTER_W, POSTER_H = 3840, 2160

NAVY = "#07111f"
INK = "#0f172a"
SLATE = "#334155"
MUTED = "#64748b"
SOFT = "#f8fafc"
LINE = "#dbeafe"
BLUE = "#2563eb"
CYAN = "#22d3ee"
GREEN = "#16a34a"
AMBER = "#f59e0b"
RED = "#dc2626"
PURPLE = "#7c3aed"


def f(size, bold=False):
    paths = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


F = {
    "display": f(78, True),
    "h1": f(58, True),
    "h2": f(38, True),
    "h3": f(28, True),
    "body": f(25),
    "body_b": f(25, True),
    "small": f(18),
    "small_b": f(18, True),
    "tiny": f(14),
}


def rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


def crop_fill(path, size):
    img = Image.open(path).convert("RGB")
    tw, th = size
    scale = max(tw / img.width, th / img.height)
    resized = img.resize((int(img.width * scale), int(img.height * scale)), Image.Resampling.LANCZOS)
    x = (resized.width - tw) // 2
    y = (resized.height - th) // 2
    return resized.crop((x, y, x + tw, y + th))


def wrap(draw, text, font, width):
    words = text.split()
    lines = []
    line = ""
    for word in words:
        test = f"{line} {word}".strip()
        if draw.textbbox((0, 0), test, font=font)[2] <= width:
            line = test
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def text(draw, xy, value, font, fill, width=None, line_gap=8, max_lines=None):
    x, y = xy
    if width:
        lines = wrap(draw, value, font, width)
    else:
        lines = value.splitlines()
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + line_gap
    return y


def rounded(draw, box, fill, outline=None, radius=28, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def paste_round(base, img, box, radius=32):
    x1, y1, x2, y2 = box
    img = img.resize((x2 - x1, y2 - y1), Image.Resampling.LANCZOS)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width, img.height), radius=radius, fill=255)
    base.paste(img, (x1, y1), mask)


def add_header(draw, title, eyebrow="i-Hub S4 Grant Proposal | MVP / Validation Stage"):
    draw.text((92, 54), eyebrow, font=F["small_b"], fill=BLUE)
    draw.text((90, 88), title, font=F["h1"], fill=INK)


def bullet_list(draw, x, y, items, width=600, color=SLATE):
    for item in items:
        draw.ellipse((x, y + 8, x + 13, y + 21), fill=BLUE)
        y = text(draw, (x + 28, y), item, F["body"], color, width=width, line_gap=6) + 10
    return y


def add_footer(draw, idx, total=12):
    draw.line((90, 1014, 1830, 1014), fill="#e2e8f0", width=2)
    draw.text((90, 1030), "EyeSpot Video Analytics", font=F["tiny"], fill=MUTED)
    draw.text((1710, 1030), f"{idx:02d}/{total:02d}", font=F["tiny"], fill=MUTED)


def new_slide(bg=SOFT):
    return Image.new("RGB", (W, H), bg)


def detection_img():
    for p in [DETECT / "val_batch1_pred.jpg", DETECT / "val_batch0_pred.jpg", VAL / "val_batch0_pred.jpg"]:
        if p.exists():
            return p
    return MEDIA / "hero-detection.jpg"


def dashboard_mockup(width=1120, height=700):
    img = Image.new("RGB", (width, height), "#07111f")
    d = ImageDraw.Draw(img)
    rounded(d, (0, 0, width - 1, height - 1), "#07111f", outline="#1e293b", radius=30, width=2)
    d.rectangle((0, 0, 92, height), fill="#0b1220")
    for i, y in enumerate([75, 145, 215, 285, 355]):
        color = BLUE if i == 1 else "#334155"
        rounded(d, (24, y, 68, y + 44), color, radius=12)
    d.text((122, 45), "EyeSpot Command Center", font=f(28, True), fill="white")
    d.text((122, 82), "Retail security | Live monitoring | AI alerts", font=f(16), fill="#94a3b8")
    # Metrics
    metrics = [("24", "Live Cameras"), ("03", "Critical Alerts"), ("1.2s", "Avg Alert Latency"), ("94%", "Verified Events")]
    x = 122
    for number, label in metrics:
        rounded(d, (x, 120, x + 212, 210), "#111827", outline="#1e293b", radius=18)
        d.text((x + 22, 136), number, font=f(32, True), fill="#67e8f9")
        d.text((x + 22, 178), label, font=f(15), fill="#cbd5e1")
        x += 232
    # Video feed
    rounded(d, (122, 238, 745, 640), "#0b1220", outline="#38bdf8", radius=22, width=3)
    d.text((148, 260), "Camera 04 | High-value aisle", font=f(18, True), fill="white")
    frame = crop_fill(detection_img(), (565, 295))
    paste_round(img, frame, (148, 300, 713, 595), radius=16)
    rounded(d, (148, 606, 713, 630), "#7f1d1d", radius=10)
    d.text((166, 608), "CRITICAL: suspicious concealment pattern detected", font=f(14, True), fill="#fee2e2")
    # Right panel
    rounded(d, (775, 238, width - 36, 640), "#f8fafc", radius=22)
    d.text((805, 268), "Alert Review", font=f(23, True), fill=INK)
    alerts = [
        ("Critical", "Concealment pattern", RED),
        ("Warning", "Queue threshold crossed", AMBER),
        ("Info", "Staff returned to register", GREEN),
    ]
    y = 318
    for sev, detail, color in alerts:
        rounded(d, (805, y, width - 70, y + 58), "white", outline="#e2e8f0", radius=14)
        d.ellipse((830, y + 18, 854, y + 42), fill=color)
        d.text((878, y + 9), sev, font=f(15, True), fill=INK)
        d.text((878, y + 32), detail, font=f(12), fill=SLATE)
        y += 70
    # Chart
    d.text((805, 545), "Daily evidence queue", font=f(14, True), fill=INK)
    base_y = 620
    for i, bar in enumerate([48, 30, 60, 42, 76, 55]):
        x1 = 805 + i * 42
        d.rounded_rectangle((x1, base_y - bar, x1 + 24, base_y), radius=7, fill=BLUE if i != 4 else CYAN)
    return img


def hero_background():
    path = MEDIA / "hero-detection.jpg"
    if path.exists():
        bg = crop_fill(path, (W, H)).filter(ImageFilter.GaussianBlur(7))
        overlay = Image.new("RGB", (W, H), NAVY)
        return Image.blend(bg, overlay, 0.78)
    return Image.new("RGB", (W, H), NAVY)


def slide_01():
    img = hero_background()
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, H), fill=(7, 17, 31,))  # stable top layer for crisp contrast
    # Subtle diagonal panel
    d.polygon([(1040, 0), (1920, 0), (1920, 1080), (820, 1080)], fill="#0f172a")
    d.text((90, 92), "EyeSpot", font=f(96, True), fill="white")
    d.text((94, 197), "Video Analytics", font=f(62, True), fill="#bae6fd")
    text(d, (96, 305), "Transform existing CCTV into proactive AI security intelligence.", f(32), "#e2e8f0", width=760, line_gap=8)
    badges = [("MVP / Validation Stage", BLUE), ("AI + Computer Vision", GREEN), ("B2B + B2G", PURPLE)]
    x = 96
    for label, color in badges:
        rounded(d, (x, 440, x + 250, 490), color, radius=25)
        d.text((x + 24, 452), label, font=f(18, True), fill="white")
        x += 275
    d.text((96, 835), "i-Hub Startup Srujan Seed Support (S4)", font=f(25, True), fill="#67e8f9")
    d.text((96, 875), "Grant Proposal Deck | Prepared for product-market validation", font=f(20), fill="#cbd5e1")
    mock = dashboard_mockup(1120, 700)
    paste_round(img, mock, (1015, 225, 1820, 765), radius=36)
    rounded(d, (1038, 800, 1796, 935), "#f8fafc", radius=25)
    d.text((1075, 832), "Recommended grant ask", font=f(21, True), fill=INK)
    d.text((1075, 868), "INR 10 Lakhs", font=f(42, True), fill=BLUE)
    d.text((1400, 881), "adjustable to portal limits", font=f(18), fill=MUTED)
    return img


def slide_02():
    img = new_slide()
    d = ImageDraw.Draw(img)
    add_header(d, "The Security Gap")
    text(d, (92, 180), "CCTV has become common infrastructure, but most camera networks still act as archives rather than real-time decision systems.", F["body"], SLATE, width=1120)
    cards = [
        ("Passive Recording", "Incidents are usually reviewed after loss, injury or breach has already happened.", RED),
        ("Human Attention Limit", "Security teams cannot continuously watch dozens of live feeds with reliable accuracy.", AMBER),
        ("No Contextual Alerts", "Basic motion/object alerts miss behavior patterns and generate alert fatigue.", BLUE),
    ]
    x = 92
    for title, desc, color in cards:
        rounded(d, (x, 305, x + 535, 715), "white", outline="#e2e8f0", radius=32, width=2)
        d.ellipse((x + 42, 355, x + 102, 415), fill=color)
        d.text((x + 42, 455), title, font=F["h2"], fill=INK)
        text(d, (x + 42, 520), desc, F["body"], SLATE, width=430, line_gap=7)
        x += 585
    rounded(d, (92, 785, 1828, 940), INK, radius=34)
    d.text((135, 825), "Opportunity", font=F["h2"], fill="white")
    text(d, (430, 825), "Upgrade installed CCTV with AI that detects risk, creates evidence, and helps the operator act while the incident is still unfolding.", F["body"], "#e2e8f0", width=1270, line_gap=7)
    add_footer(d, 2)
    return img


def slide_03():
    img = new_slide()
    d = ImageDraw.Draw(img)
    add_header(d, "Solution: CCTV To Actionable AI")
    text(d, (92, 178), "EyeSpot adds a software intelligence layer on top of existing camera feeds. The system detects behavior, not just pixels.", F["body"], SLATE, width=1080)
    steps = [
        ("Existing CCTV", "RTSP/IP camera feeds"),
        ("AI Inference", "object, person and pose cues"),
        ("Tracking", "consistent person timeline"),
        ("Behavior Fusion", "zone + sustained evidence"),
        ("Dashboard", "alert, evidence and review"),
    ]
    x = 95
    y = 350
    for i, (head, body) in enumerate(steps):
        rounded(d, (x, y, x + 305, y + 210), "white", outline="#bfdbfe", radius=28, width=3)
        d.text((x + 28, y + 45), head, font=F["h3"], fill=INK)
        text(d, (x + 28, y + 92), body, F["small"], SLATE, width=240)
        if i < len(steps) - 1:
            d.line((x + 320, y + 105, x + 385, y + 105), fill=BLUE, width=7)
            d.polygon([(x + 395, y + 105), (x + 365, y + 85), (x + 365, y + 125)], fill=BLUE)
        x += 365
    outcomes = [
        ("Faster Response", "alerts during incident"),
        ("Lower Hardware Cost", "uses current cameras"),
        ("Better Evidence", "timestamped frames"),
        ("Scalable Modules", "retail + safety + compliance"),
    ]
    x = 95
    for title, sub in outcomes:
        rounded(d, (x, 720, x + 395, 890), "#eff6ff", outline="#dbeafe", radius=24)
        d.text((x + 28, 755), title, font=F["h3"], fill=BLUE)
        d.text((x + 28, 805), sub, font=F["body"], fill=SLATE)
        x += 435
    add_footer(d, 3)
    return img


def slide_04():
    img = new_slide("#eef6ff")
    d = ImageDraw.Draw(img)
    add_header(d, "Product Prototype")
    text(d, (92, 178), "The MVP includes camera workflows, live monitoring, alert review, analytics and detection outputs.", F["body"], SLATE, width=980)
    mock = dashboard_mockup(1250, 780)
    paste_round(img, mock, (90, 250, 1305, 930), radius=34)
    rounded(d, (1370, 250, 1828, 930), "white", outline="#dbeafe", radius=32)
    d.text((1410, 292), "MVP Modules", font=F["h2"], fill=INK)
    bullet_list(d, 1410, 365, [
        "Shoplifting / concealment behavior",
        "Weapon and high-risk object detection",
        "Queue, crowd and zone intelligence",
        "Staff absence and compliance alerts",
        "Evidence review and retraining workflow",
    ], width=355)
    add_footer(d, 4)
    return img


def slide_05():
    img = new_slide()
    d = ImageDraw.Draw(img)
    add_header(d, "Technical Architecture")
    layers = [
        ("Camera Layer", "Existing CCTV/IP cameras, RTSP streams, site zones", "#e0f2fe"),
        ("Inference Layer", "YOLO-family models, tracking, pose/body cues, frame sampling", "#dcfce7"),
        ("Behavior Layer", "Temporal evidence scoring, risk thresholds, false-positive controls", "#fef3c7"),
        ("Application Layer", "FastAPI backend, alert APIs, React dashboard, reports", "#ede9fe"),
        ("Governance Layer", "Human review, privacy-first evidence storage, audit trail", "#fee2e2"),
    ]
    y = 230
    for title, body, fill in layers:
        rounded(d, (180, y, 1740, y + 120), fill, outline="#cbd5e1", radius=24, width=2)
        d.text((225, y + 34), title, font=F["h3"], fill=INK)
        text(d, (590, y + 32), body, F["body"], SLATE, width=1000)
        y += 140
    rounded(d, (180, 905, 1740, 970), INK, radius=20)
    d.text((220, 924), "Deployment principle:", font=F["small_b"], fill="#67e8f9")
    d.text((430, 924), "edge/on-prem preferred for privacy and lower bandwidth; cloud-assisted options where suitable.", font=F["small"], fill="#e2e8f0")
    add_footer(d, 5)
    return img


def slide_06():
    img = new_slide()
    d = ImageDraw.Draw(img)
    add_header(d, "Innovation: Timeline-Based Intelligence")
    text(d, (92, 178), "EyeSpot is designed to reduce false alarms by validating risk across time, place and behavior context.", F["body"], SLATE, width=1100)
    rounded(d, (110, 300, 870, 850), "#f8fafc", outline="#cbd5e1", radius=34)
    d.text((155, 345), "Traditional Analytics", font=F["h2"], fill=INK)
    bullet_list(d, 155, 425, [
        "Motion or object in one frame",
        "Limited behavior context",
        "Higher alert fatigue",
        "Mostly forensic review",
    ], width=560, color=SLATE)
    rounded(d, (1045, 300, 1810, 850), "#eff6ff", outline="#bfdbfe", radius=34)
    d.text((1090, 345), "EyeSpot Approach", font=F["h2"], fill=BLUE)
    bullet_list(d, 1090, 425, [
        "Person/object detection plus tracking",
        "Zone, pose and behavior timeline",
        "Corroborated evidence before high-risk alert",
        "Human review loop for safer deployment",
    ], width=590, color=SLATE)
    d.line((920, 575, 1005, 575), fill=BLUE, width=8)
    d.polygon([(1025, 575), (990, 550), (990, 600)], fill=BLUE)
    add_footer(d, 6)
    return img


def slide_07():
    img = new_slide()
    d = ImageDraw.Draw(img)
    add_header(d, "Market Focus And Customer Segments")
    text(d, (92, 178), "Start with focused pilots where CCTV already exists and incident response has measurable value.", F["body"], SLATE, width=980)
    segments = [
        ("Retail Chains", "shoplifting, queue, staff absence", BLUE),
        ("Malls & Campuses", "crowding, zones, public safety", GREEN),
        ("Warehouses", "restricted areas, compliance, PPE", AMBER),
        ("Government Sites", "public safety, evidence, monitoring", PURPLE),
    ]
    positions = [(130, 320), (1010, 320), (130, 640), (1010, 640)]
    for (title, body, color), (x, y) in zip(segments, positions):
        rounded(d, (x, y, x + 760, y + 230), "white", outline="#e2e8f0", radius=30)
        d.ellipse((x + 40, y + 55, x + 110, y + 125), fill=color)
        d.text((x + 140, y + 52), title, font=F["h2"], fill=INK)
        text(d, (x + 140, y + 112), body, F["body"], SLATE, width=520)
    add_footer(d, 7)
    return img


def slide_08():
    img = new_slide()
    d = ImageDraw.Draw(img)
    add_header(d, "Business Model")
    cards = [
        ("1", "Paid Pilot", "5-25 cameras, setup, dashboard and pilot report", "INR 1.5-2.5L / pilot"),
        ("2", "Per-Camera SaaS", "monthly software license for standard AI modules", "INR 2,000-3,000 / camera / month"),
        ("3", "Enterprise", "on-prem, APIs, custom models and support SLA", "annual custom contract"),
    ]
    x = 115
    for n, head, body, price in cards:
        rounded(d, (x, 300, x + 525, 760), "white", outline="#dbeafe", radius=34, width=2)
        d.ellipse((x + 42, 352, x + 112, 422), fill=BLUE)
        d.text((x + 66, 365), n, font=F["h3"], fill="white")
        d.text((x + 42, 470), head, font=F["h2"], fill=INK)
        text(d, (x + 42, 535), body, F["body"], SLATE, width=420)
        rounded(d, (x + 42, 670, x + 475, 720), "#eff6ff", radius=18)
        d.text((x + 62, 682), price, font=F["small_b"], fill=BLUE)
        x += 610
    rounded(d, (115, 830, 1805, 940), INK, radius=28)
    d.text((155, 862), "Channel route:", font=F["h3"], fill="#67e8f9")
    d.text((380, 866), "CCTV installers, system integrators, retail consultants and government safety partners.", font=F["body"], fill="#e2e8f0")
    add_footer(d, 8)
    return img


def slide_09():
    img = new_slide()
    d = ImageDraw.Draw(img)
    add_header(d, "Competitive Differentiation")
    headers = ["Capability", "Traditional CCTV/VMS", "Narrow AI Tools", "EyeSpot"]
    rows = [
        ["Works with existing cameras", "Partial", "Yes", "Yes"],
        ["Real-time behavior alerts", "Limited", "Niche", "Multi-module"],
        ["Timeline-based evidence", "Weak", "Partial", "Core USP"],
        ["Retail + safety + compliance", "Fragmented", "Limited", "Unified"],
        ["Edge/on-prem privacy option", "Varies", "Varies", "Designed-in"],
    ]
    x0, y0 = 115, 245
    widths = [460, 430, 390, 390]
    row_h = 92
    x = x0
    for i, head in enumerate(headers):
        rounded(d, (x, y0, x + widths[i], y0 + 76), INK if i != 3 else BLUE, radius=18)
        d.text((x + 20, y0 + 22), head, font=F["small_b"], fill="white")
        x += widths[i] + 16
    y = y0 + 96
    for row in rows:
        x = x0
        for i, cell in enumerate(row):
            fill = "white" if i != 3 else "#eff6ff"
            rounded(d, (x, y, x + widths[i], y + row_h), fill, outline="#e2e8f0", radius=18)
            color = INK if i == 0 else (BLUE if i == 3 else SLATE)
            font = F["small_b"] if i in [0, 3] else F["small"]
            text(d, (x + 18, y + 24), cell, font, color, width=widths[i] - 36, line_gap=3)
            x += widths[i] + 16
        y += row_h + 16
    add_footer(d, 9)
    return img


def slide_10():
    img = new_slide()
    d = ImageDraw.Draw(img)
    add_header(d, "Grant Utilization Plan")
    text(d, (92, 178), "Recommended ask: INR 10 lakhs, aligned to i-Hub S4 support range for PoC/MVP to product-market progression.", F["body"], SLATE, width=1200)
    items = [
        ("Dataset + Annotation", 20, BLUE),
        ("GPU / Edge Pilot Infra", 25, GREEN),
        ("Model Validation + QA", 15, AMBER),
        ("Pilot Deployment", 15, PURPLE),
        ("Security / IP / Legal", 10, RED),
        ("Docs + GTM Material", 15, CYAN),
    ]
    x0, y0 = 125, 330
    for idx, (label, pct, color) in enumerate(items):
        y = y0 + idx * 90
        d.text((x0, y), label, font=F["small_b"], fill=INK)
        rounded(d, (x0 + 410, y + 4, x0 + 1210, y + 42), "#e2e8f0", radius=16)
        rounded(d, (x0 + 410, y + 4, x0 + 410 + int(800 * pct / 30), y + 42), color, radius=16)
        d.text((x0 + 1240, y + 2), f"{pct}%", font=F["small_b"], fill=SLATE)
    rounded(d, (1430, 330, 1790, 795), INK, radius=34)
    d.text((1480, 390), "Output", font=F["h2"], fill="#67e8f9")
    text(d, (1480, 470), "1-3 pilots\nvalidated metrics\ncustomer-ready product\ncommercial proposal", F["body"], "#e2e8f0", width=260, line_gap=18)
    add_footer(d, 10)
    return img


def slide_11():
    img = new_slide()
    d = ImageDraw.Draw(img)
    add_header(d, "12-Month Execution Roadmap")
    phases = [
        ("M1-M2", "MVP Hardening", "deployment package, data plan, success metrics"),
        ("M3-M5", "Pilot Deployment", "site setup, camera integration, pilot report"),
        ("M6-M8", "Productization", "dashboard workflows, integrations, validation"),
        ("M9-M12", "Commercial Readiness", "paid conversion proposals, compliance docs, partner sales"),
    ]
    x = 115
    y = 315
    for idx, (m, title, body) in enumerate(phases):
        color = [BLUE, GREEN, AMBER, PURPLE][idx]
        rounded(d, (x, y, x + 390, y + 430), "white", outline="#dbeafe", radius=32, width=2)
        d.text((x + 34, y + 42), m, font=F["h2"], fill=color)
        d.text((x + 34, y + 112), title, font=F["h3"], fill=INK)
        text(d, (x + 34, y + 170), body, F["body"], SLATE, width=300, line_gap=8)
        if idx < 3:
            d.line((x + 400, y + 215, x + 465, y + 215), fill=BLUE, width=7)
            d.polygon([(x + 478, y + 215), (x + 448, y + 195), (x + 448, y + 235)], fill=BLUE)
        x += 445
    rounded(d, (115, 830, 1805, 940), "#eff6ff", outline="#bfdbfe", radius=28)
    d.text((155, 858), "Final measurable objective:", font=F["h3"], fill=BLUE)
    d.text((500, 862), "pilot validation, improved model reliability, first paid customer conversion path.", font=F["body"], fill=SLATE)
    add_footer(d, 11)
    return img


def slide_12():
    img = hero_background()
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, H), fill=(7, 17, 31))
    d.text((92, 95), "The Ask", font=f(84, True), fill="white")
    text(d, (96, 200), "Support EyeSpot in moving from MVP validation to pilot-ready product and first commercial deployments.", f(34), "#dbeafe", width=920, line_gap=10)
    cards = [
        ("Grant", "INR 10 Lakhs", "adjustable to portal limits"),
        ("Stage", "MVP / Validation", "working prototype assets exist"),
        ("Support", "B2B + B2G", "pilot access and market validation"),
    ]
    x = 96
    for title, main, sub in cards:
        rounded(d, (x, 405, x + 500, 610), "#f8fafc", radius=30)
        d.text((x + 36, 440), title, font=F["h3"], fill=MUTED)
        d.text((x + 36, 490), main, font=F["h2"], fill=BLUE)
        d.text((x + 36, 548), sub, font=F["small"], fill=SLATE)
        x += 540
    rounded(d, (96, 750, 1760, 920), "#0f172a", outline="#334155", radius=32)
    d.text((140, 790), "Why approve:", font=F["h2"], fill="#67e8f9")
    text(d, (405, 792), "clear problem, existing MVP, measurable pilot plan, scalable B2B/B2G model, and strong fit with PoC-to-product-market support.", F["body"], "#e2e8f0", width=1180, line_gap=8)
    d.text((96, 1008), "Prepared for i-Hub Startup Srujan Seed Support (S4)", font=F["small"], fill="#cbd5e1")
    return img


SLIDE_FUNCS = [
    slide_01,
    slide_02,
    slide_03,
    slide_04,
    slide_05,
    slide_06,
    slide_07,
    slide_08,
    slide_09,
    slide_10,
    slide_11,
    slide_12,
]


def create_poster():
    img = Image.new("RGB", (POSTER_W, POSTER_H), SOFT)
    d = ImageDraw.Draw(img)
    # Left brand panel
    d.rectangle((0, 0, 1280, POSTER_H), fill=NAVY)
    d.text((130, 145), "EyeSpot", font=f(150, True), fill="white")
    d.text((138, 310), "Video Analytics", font=f(88, True), fill="#bae6fd")
    text(d, (140, 455), "AI CCTV analytics for real-time security, retail loss prevention and public safety.", f(48), "#e2e8f0", width=910, line_gap=16)
    badges = [
        ("MVP / Validation", BLUE),
        ("B2B + B2G", GREEN),
        ("Grant Ask: INR 10 Lakhs", PURPLE),
    ]
    y = 680
    for label, color in badges:
        rounded(d, (140, y, 850, y + 92), color, radius=46)
        d.text((184, y + 25), label, font=f(34, True), fill="white")
        y += 122
    rounded(d, (140, 1210, 1070, 1675), "#0f172a", outline="#334155", radius=42)
    d.text((200, 1280), "Grant Fit", font=f(60, True), fill="#67e8f9")
    text(d, (200, 1380), "i-Hub S4 supports innovators moving PoC/MVP toward product-market validation. EyeSpot already has a software MVP, detection outputs and a clear pilot plan.", f(36), "#dbeafe", width=760, line_gap=12)
    d.text((140, 1990), "Prepared for i-Hub Startup Srujan Seed Support (S4)", font=f(29, True), fill="#cbd5e1")
    d.text((140, 2040), "Prototype poster | Upload as JPG/PNG in portal", font=f(24), fill="#94a3b8")

    # Right product area
    d.text((1430, 120), "Prototype Snapshot", font=f(82, True), fill=INK)
    text(d, (1435, 235), "Existing CCTV feeds are processed through AI inference, behavior scoring and evidence review.", f(34), SLATE, width=1900)
    mock = dashboard_mockup(1800, 1120)
    paste_round(img, mock, (1430, 355, 3550, 1570), radius=58)

    # Bottom cards
    cards = [
        ("01 Problem", "Passive CCTV records after loss, while manual monitoring misses real-time events.", RED),
        ("02 Solution", "EyeSpot turns existing cameras into AI alerts with evidence and operator review.", BLUE),
        ("03 Innovation", "Timeline-based behavior intelligence reduces noisy single-frame alerts.", GREEN),
        ("04 Outcome", "Pilot-ready product path with measurable safety, response and ROI metrics.", AMBER),
    ]
    x = 1430
    for title, body, color in cards:
        rounded(d, (x, 1690, x + 500, 2025), "white", outline="#e2e8f0", radius=40)
        d.ellipse((x + 42, 1750, x + 102, 1810), fill=color)
        d.text((x + 125, 1755), title, font=f(31, True), fill=INK)
        text(d, (x + 42, 1850), body, f(28), SLATE, width=410, line_gap=8)
        x += 530

    jpg = BASE / "01_EyeSpot_FINAL_Professional_Prototype_Poster.jpg"
    png = BASE / "01_EyeSpot_FINAL_Professional_Prototype_Poster.png"
    img.save(jpg, quality=93, optimize=True)
    img.save(png, optimize=True)
    return jpg, png


def create_slide_art():
    paths = []
    for i, fn in enumerate(SLIDE_FUNCS, start=1):
        slide = fn()
        out = SLIDE_DIR / f"slide_{i:02d}.jpg"
        slide.save(out, quality=91, optimize=True)
        paths.append(out)
    return paths


def create_pptx(slide_paths):
    prs = Presentation()
    prs.slide_width = Inches(13.333333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    for path in slide_paths:
        slide = prs.slides.add_slide(blank)
        slide.shapes.add_picture(str(path), 0, 0, width=prs.slide_width, height=prs.slide_height)
    out = BASE / "02_EyeSpot_FINAL_Professional_iHub_Pitch_Deck.pptx"
    prs.save(out)
    return out


def create_pdf(slide_paths):
    out = BASE / "02_EyeSpot_FINAL_Professional_iHub_Pitch_Deck.pdf"
    images = [Image.open(path).convert("RGB") for path in slide_paths]
    images[0].save(out, "PDF", resolution=150.0, save_all=True, append_images=images[1:])
    return out


def create_readme(files):
    out = BASE / "README_USE_THIS_FINAL_PACKAGE.md"
    lines = [
        "# EyeSpot FINAL Professional i-Hub Upload Package",
        "",
        "Use this folder for the final upload. It replaces all earlier drafts.",
        "",
        "## Upload Priority",
        "",
        "1. Prototype image: `01_EyeSpot_FINAL_Professional_Prototype_Poster.jpg`",
        "2. Pitch deck PDF: `02_EyeSpot_FINAL_Professional_iHub_Pitch_Deck.pdf`",
        "3. Pitch deck PPTX: `02_EyeSpot_FINAL_Professional_iHub_Pitch_Deck.pptx` if the portal asks for PowerPoint.",
        "",
        "## Portal Choices",
        "",
        "- Stage: Validation / Minimum Viable Product (MVP)",
        "- Domain: Artificial Intelligence, Computer Vision, Safety and Security, Retail Tech",
        "- Support type: B2B and B2G",
        "- Recommended grant ask: INR 10 Lakhs, adjustable to portal limits",
        "",
        "## i-Hub Fit",
        "",
        "Official i-Hub Srujan pages describe S4 as support for moving Proof of Concept to Product/Market Stage with grants in the INR 2.5-10 lakh range.",
        "",
        "## Files",
        "",
    ]
    for p in files:
        lines.append(f"- `{p.name}` ({p.stat().st_size / (1024 * 1024):.2f} MB)")
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main():
    poster_jpg, poster_png = create_poster()
    slides = create_slide_art()
    pptx = create_pptx(slides)
    pdf = create_pdf(slides)
    readme = create_readme([poster_jpg, poster_png, pptx, pdf])
    for p in [readme, poster_jpg, poster_png, pptx, pdf]:
        print(f"{p.name}: {p.stat().st_size / (1024 * 1024):.2f} MB")


if __name__ == "__main__":
    main()
