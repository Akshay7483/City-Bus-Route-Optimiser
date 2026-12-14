"""Generate the 9-slide Alliance University format PowerPoint presentation
for City Bus Route Optimiser (DSA II).
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# Exact palette matched to the uploaded Alliance University template
NAVY = RGBColor(0, 33, 87)        # #002157
MAROON = RGBColor(139, 0, 0)      # #8B0000
CRIMSON = RGBColor(185, 28, 28)   # #B91C1C
GOLD = RGBColor(201, 162, 77)     # #C9A24D
ICE_BLUE = RGBColor(238, 243, 250)
SOFT_PINK = RGBColor(253, 236, 235)
BORDER_GRAY = RGBColor(214, 224, 238)
DARK_TEXT = RGBColor(17, 24, 39)
MUTED_TEXT = RGBColor(55, 65, 81)
WHITE = RGBColor(255, 255, 255)

FONT_NAME = "Calibri"


def _create_title_backdrop(img_path: Path) -> None:
    """Render a clean 16:9 Alliance-style ribbon & soft-wave backdrop PNG."""
    w, h = 1920, 1080
    img = Image.new("RGB", (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(img, "RGBA")

    # Subtle wave curves at bottom-left
    for i in range(18):
        pts = []
        offset = i * 11
        for x in range(0, 1150, 30):
            y = 980 - int(180 * math.sin(x / 360.0)) + offset - 90
            pts.append((x, y))
        draw.line(pts, fill=(219, 230, 245, 95), width=2)

    # Top-right curved gold, crimson, and navy ribbons
    gold_top = [(1040, 0), (1920, 0), (1920, 295)]
    for x in range(1040, 1921, 20):
        t = (x - 1040) / 880.0
        y = int(285 * (t ** 1.45))
        gold_top.append((x, y))
    draw.polygon([(1030, 0), (1920, 0), (1920, 290), (1460, 130)], fill=(201, 162, 77, 230))

    crimson_poly = [(1060, 0), (1920, 0), (1920, 278)]
    for x in range(1920, 1059, -20):
        t = (x - 1060) / 860.0
        y = int(272 * (t ** 1.35))
        crimson_poly.append((x, y))
    draw.polygon(crimson_poly, fill=(139, 0, 0, 255))

    navy_poly = [(1110, 0), (1920, 0), (1920, 238)]
    for x in range(1920, 1109, -20):
        t = (x - 1110) / 810.0
        y = int(235 * (t ** 1.35))
        navy_poly.append((x, y))
    draw.polygon(navy_poly, fill=(0, 33, 87, 255))

    # Bottom-right curved gold, crimson, and navy ribbons
    draw.polygon([(1050, 1080), (1920, 1080), (1920, 770), (1540, 965)], fill=(201, 162, 77, 235))
    draw.polygon([(1120, 1080), (1920, 1080), (1920, 792), (1570, 978)], fill=(139, 0, 0, 255))
    draw.polygon([(1210, 1080), (1920, 1080), (1920, 825), (1600, 995)], fill=(0, 33, 87, 255))

    # Left-edge maroon vertical strip matching Slide 1
    draw.rectangle([0, 445, 36, 685], fill=(139, 0, 0, 255))

    img.save(img_path, format="PNG")


def _add_content_frame(slide) -> None:
    """Apply the exact Maroon-left + Navy-right outer frame and white inner card."""
    # Left maroon half
    left_bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(7.62), Inches(7.5))
    left_bg.fill.solid()
    left_bg.fill.fore_color.rgb = MAROON
    left_bg.line.fill.background()

    # Right navy half
    right_bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7.62), Inches(0), Inches(5.713), Inches(7.5))
    right_bg.fill.solid()
    right_bg.fill.fore_color.rgb = NAVY
    right_bg.line.fill.background()

    # White main card
    card = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.30), Inches(0.38), Inches(12.73), Inches(6.72))
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.fill.background()

    # Right-edge accent tab
    tab = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(13.09), Inches(2.74), Inches(0.243), Inches(2.02))
    tab.fill.solid()
    tab.fill.fore_color.rgb = RGBColor(38, 22, 82)
    tab.line.fill.background()


def _add_slide_title(slide, title_text: str) -> None:
    tb = slide.shapes.add_textbox(Inches(0.66), Inches(0.55), Inches(11.8), Inches(0.65))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = FONT_NAME
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = DARK_TEXT


def _add_alliance_brand(slide, left: float, top: float, centered: bool = False) -> None:
    """Render clean Alliance University + NAAC Grade A+ header block."""
    w = Inches(8.6) if centered else Inches(6.8)
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), w, Inches(1.1))
    tf = tb.text_frame
    tf.word_wrap = True

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER if centered else PP_ALIGN.LEFT
    r1 = p1.add_run()
    r1.text = "ALLIANCE UNIVERSITY"
    r1.font.name = "Georgia"
    r1.font.size = Pt(22)
    r1.font.bold = True
    r1.font.color.rgb = MAROON

    r_sep = p1.add_run()
    r_sep.text = "   |   "
    r_sep.font.name = FONT_NAME
    r_sep.font.size = Pt(20)
    r_sep.font.color.rgb = MUTED_TEXT

    r2 = p1.add_run()
    r2.text = "NAAC GRADE A+"
    r2.font.name = FONT_NAME
    r2.font.size = Pt(18)
    r2.font.bold = True
    r2.font.color.rgb = CRIMSON

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER if centered else PP_ALIGN.LEFT
    p2.space_before = Pt(4)
    r3 = p2.add_run()
    r3.text = "Alliance School of Advanced Computing"
    r3.font.name = FONT_NAME
    r3.font.size = Pt(15)
    r3.font.bold = True
    r3.font.color.rgb = MAROON if not centered else DARK_TEXT


def _add_rounded_card(slide, left, top, width, height, title: str, bullets: list[str]) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.08
    box.fill.solid()
    box.fill.fore_color.rgb = ICE_BLUE
    box.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.25), Inches(top + 0.18), Inches(width - 0.5), Inches(height - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = FONT_NAME
    p0.font.size = Pt(18)
    p0.font.bold = True
    p0.font.color.rgb = NAVY
    p0.space_after = Pt(6)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"\u2022  {b}"
        p.font.name = FONT_NAME
        p.font.size = Pt(14)
        p.font.color.rgb = DARK_TEXT
        p.space_after = Pt(4)


def _add_pipeline_box(slide, left, top, width, height, fill_color, title: str, subtitle: str) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.adjustments[0] = 0.14
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()

    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = title
    p1.font.name = FONT_NAME
    p1.font.size = Pt(13)
    p1.font.bold = True
    p1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(3)
    p2.text = subtitle
    p2.font.name = FONT_NAME
    p2.font.size = Pt(11)
    p2.font.color.rgb = WHITE


def _add_arrow(slide, left, top, direction: str = "right") -> None:
    shape_type = {
        "right": MSO_SHAPE.RIGHT_ARROW,
        "left": MSO_SHAPE.LEFT_ARROW,
        "down": MSO_SHAPE.DOWN_ARROW,
    }[direction]
    w, h = (Inches(0.28), Inches(0.24)) if direction in ("right", "left") else (Inches(0.24), Inches(0.32))
    arr = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), w, h)
    arr.fill.solid()
    arr.fill.fore_color.rgb = MAROON
    arr.line.fill.background()


def build_presentation(output_path: Path) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    assets_dir = Path(__file__).resolve().parent / "assets"
    slide1_bg = assets_dir / "slide1_template.png"
    logo_img = assets_dir / "alliance_logo.png"

    # ------------------------------------------------------------------
    # SLIDE 1: EXACT ALLIANCE UNIVERSITY FRONT PAGE TEMPLATE
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    if slide1_bg.exists():
        s1.shapes.add_picture(str(slide1_bg), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
    else:
        backdrop_path = output_path.parent / "_title_backdrop.png"
        _create_title_backdrop(backdrop_path)
        s1.shapes.add_picture(str(backdrop_path), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
        _add_alliance_brand(s1, left=1.45, top=0.55, centered=False)

    # Micro Project / Title / Batch (matched to template coordinates)
    tb1 = s1.shapes.add_textbox(Inches(1.56), Inches(1.94), Inches(7.4), Inches(1.65))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    for idx, (text, sz) in enumerate([
        ("Micro Project", 21),
        ("Project Title: City Bus Route Optimiser", 20),
        ("Batch : 2023 - 2027", 16.5),
    ]):
        p = tf1.paragraphs[0] if idx == 0 else tf1.add_paragraph()
        p.text = text
        p.font.name = FONT_NAME
        p.font.size = Pt(sz)
        p.font.bold = True
        p.font.color.rgb = DARK_TEXT
        p.space_after = Pt(11 if idx < 2 else 2)

    # Review No / Batch No (exact two-column label + colon alignment)
    rev_lbl = s1.shapes.add_textbox(Inches(0.75), Inches(3.64), Inches(2.5), Inches(0.66))
    rltf = rev_lbl.text_frame
    for idx, t in enumerate(["Review No", "Batch No"]):
        p = rltf.paragraphs[0] if idx == 0 else rltf.add_paragraph()
        p.text = t
        p.font.name = FONT_NAME
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = NAVY

    rev_val = s1.shapes.add_textbox(Inches(3.52), Inches(3.64), Inches(2.6), Inches(0.66))
    rvtf = rev_val.text_frame
    for idx, t in enumerate([": I", ": [Batch No]"]):
        p = rvtf.paragraphs[0] if idx == 0 else rvtf.add_paragraph()
        p.text = t
        p.font.name = FONT_NAME
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = NAVY

    # Divider line under Batch No
    line_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.80), Inches(4.36), Inches(2.15), Inches(0.035))
    line_bar.fill.solid()
    line_bar.fill.fore_color.rgb = DARK_TEXT
    line_bar.line.fill.background()

    # Presented by + aligned 3-column table (kept safely left of campus trees)
    pres_hd = s1.shapes.add_textbox(Inches(0.75), Inches(4.46), Inches(3.0), Inches(0.32))
    ph_p = pres_hd.text_frame.paragraphs[0]
    ph_p.text = "Presented by"
    ph_p.font.name = FONT_NAME
    ph_p.font.size = Pt(14.5)
    ph_p.font.bold = True
    ph_p.font.color.rgb = NAVY

    col1_tb = s1.shapes.add_textbox(Inches(0.75), Inches(4.78), Inches(2.7), Inches(1.52))
    col2_tb = s1.shapes.add_textbox(Inches(3.52), Inches(4.78), Inches(0.85), Inches(1.52))
    col3_tb = s1.shapes.add_textbox(Inches(4.45), Inches(4.78), Inches(1.85), Inches(1.52))

    rows_1 = ["Student Name", "Akshay Penumarthi", "Abhishek (Abhishek5426)", "Kumar Bidari", "U Krushnamoorthy"]
    rows_2 = ["Branch", "CSE", "CSE", "CSE", "CSE"]
    rows_3 = ["Reg No", "[Reg No]", "[Reg No]", "[Reg No]", "[Reg No]"]

    for tb, vals in ((col1_tb, rows_1), (col2_tb, rows_2), (col3_tb, rows_3)):
        tf = tb.text_frame
        for idx, val in enumerate(vals):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.text = val
            p.font.name = FONT_NAME
            p.font.size = Pt(13.5)
            p.font.bold = (idx == 0)
            p.font.color.rgb = NAVY
            p.space_after = Pt(1)

    # Mentor + Date of Review at bottom-left
    foot_lbl = s1.shapes.add_textbox(Inches(0.75), Inches(6.38), Inches(2.7), Inches(0.65))
    fltf = foot_lbl.text_frame
    for idx, t in enumerate(["Name of the Mentor", "Date of Review"]):
        p = fltf.paragraphs[0] if idx == 0 else fltf.add_paragraph()
        p.text = t
        p.font.name = FONT_NAME
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = NAVY

    foot_val = s1.shapes.add_textbox(Inches(3.52), Inches(6.38), Inches(2.9), Inches(0.65))
    fvtf = foot_val.text_frame
    for idx, t in enumerate([": [Mentor Name]", ": 14-12-2026"]):
        p = fvtf.paragraphs[0] if idx == 0 else fvtf.add_paragraph()
        p.text = t
        p.font.name = FONT_NAME
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = NAVY

    # ------------------------------------------------------------------
    # SLIDE 2: OUTLINE
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    _add_content_frame(s2)
    _add_slide_title(s2, "Outline")

    outline_tb = s2.shapes.add_textbox(Inches(0.66), Inches(1.25), Inches(10.5), Inches(4.8))
    otf = outline_tb.text_frame
    for idx, item in enumerate([
        "I.     Project Overview",
        "II.    Research Gap",
        "III.   Requirements Analysis",
        "IV.   Proposed Methodology",
        "V.    Algorithm Comparison",
        "VI.   Conclusion",
    ]):
        p = otf.paragraphs[0] if idx == 0 else otf.add_paragraph()
        p.text = item
        p.font.name = FONT_NAME
        p.font.size = Pt(22)
        p.font.color.rgb = DARK_TEXT
        p.space_after = Pt(16)

    # ------------------------------------------------------------------
    # SLIDE 3: I. PROJECT OVERVIEW
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    _add_content_frame(s3)
    _add_slide_title(s3, "I. Project Overview")

    ov_tb = s3.shapes.add_textbox(Inches(0.66), Inches(1.45), Inches(11.9), Inches(4.5))
    ov_tf = ov_tb.text_frame
    ov_tf.word_wrap = True
    p_ov = ov_tf.paragraphs[0]
    p_ov.line_spacing = 1.55
    p_ov.text = (
        "The City Bus Route Optimiser is a Data Structures and Algorithms II (DSA II) web application "
        "designed to help commuters compare two distinct definitions of an optimal bus journey across "
        "Bengaluru's BMTC transit network. Manual route lookup ignores whether a passenger prefers fewer "
        "intermediate stops or a shorter total road distance. This project models 390 real BMTC bus stops "
        "and 471 consecutive road connections from 25 trunk routes using an Adjacency List, and implements "
        "Breadth-First Search (BFS) and Dijkstra's Algorithm completely from scratch in Python and Flask. "
        "It measures real execution time using time.perf_counter() over multiple trials and presents side-by-side "
        "route comparisons through a Glassmorphism web UI with SVG graph topology, Leaflet maps, and Chart.js."
    )
    p_ov.font.name = FONT_NAME
    p_ov.font.size = Pt(17)
    p_ov.font.color.rgb = DARK_TEXT

    # ------------------------------------------------------------------
    # SLIDE 4: II. RESEARCH GAP
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    _add_content_frame(s4)
    _add_slide_title(s4, "II. Research Gap")

    gap_tb = s4.shapes.add_textbox(Inches(0.66), Inches(1.18), Inches(11.9), Inches(5.7))
    gtf = gap_tb.text_frame
    gtf.word_wrap = True

    sections = [
        ("1. Identified Research Gap", [
            "Conventional transit apps act as black boxes without showing how graph traversal works.",
            "Commuters cannot compare minimum-stop (express) vs minimum-distance routes side by side.",
            "Few educational tools expose the live Adjacency List and step-by-step node relaxations.",
        ]),
        ("2. Technical Limitations", [
            "Adjacency Matrix storage requires O(V\u00b2) memory, inefficient for sparse city bus networks.",
            "Unweighted BFS minimizes stop hops but often picks longer physical express bypasses.",
            "Full GTFS feeds (10,171+ stops) overwhelm static visualisations without clean consolidation.",
        ]),
        ("3. Need for Proposed Work", [
            "Represent consecutive BMTC road connections efficiently using an O(V + E) Adjacency List.",
            "Implement BFS and Dijkstra manually without external graph libraries to demonstrate DSA II.",
            "Measure real execution times dynamically instead of quoting theoretical bounds alone.",
        ]),
        ("4. Proposed Differentiation", [
            "Use verified Bengaluru BMTC GTFS data (390 stops, 471 edges, 25 routes) with real distances.",
            "Provide interactive SVG Graph View (offline), Leaflet Map, Network Manager, and Chart.js.",
        ]),
    ]

    first_para = True
    for heading, lines in sections:
        p_h = gtf.paragraphs[0] if first_para else gtf.add_paragraph()
        first_para = False
        p_h.text = heading
        p_h.font.name = FONT_NAME
        p_h.font.size = Pt(16)
        p_h.font.bold = True
        p_h.font.color.rgb = DARK_TEXT
        p_h.space_before = Pt(6)
        p_h.space_after = Pt(2)

        for ln in lines:
            p_l = gtf.add_paragraph()
            p_l.text = ln
            p_l.font.name = FONT_NAME
            p_l.font.size = Pt(14)
            p_l.font.color.rgb = DARK_TEXT
            p_l.space_after = Pt(1)

    # ------------------------------------------------------------------
    # SLIDE 5: III. REQUIREMENTS ANALYSIS
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    _add_content_frame(s5)
    _add_slide_title(s5, "III. Requirements Analysis")

    _add_rounded_card(s5, 0.72, 1.32, 5.75, 2.38, "Hardware Requirements", [
        "Processor: Intel i5 / Ryzen 5 or higher",
        "RAM: 4 GB minimum (lightweight in-memory graph)",
        "Storage: 50 MB free (code + BMTC JSON dataset)",
    ])
    _add_rounded_card(s5, 6.86, 1.32, 5.75, 2.38, "Software Requirements", [
        "Python 3.12+, VS Code, Git / GitHub Pages",
        "Flask 3.x, pytest (no external graph libraries)",
        "HTML5, CSS3, JavaScript, Chart.js, Leaflet.js",
    ])
    _add_rounded_card(s5, 0.72, 4.02, 5.75, 2.48, "Dataset / Resources", [
        "Vonter/bmtc-gtfs (v20261204 / Namma BMTC 2.0)",
        "390 canonical Bengaluru stops, 471 edges, 25 routes",
        "Actual distances from GTFS shape_dist_traveled (km)",
    ])
    _add_rounded_card(s5, 6.86, 4.02, 5.75, 2.48, "Constraints", [
        "25-route trunk subset from 5,005 total BMTC routes",
        "Unofficial GTFS feed; schedules vary from live traffic",
        "Non-negative road weights required for Dijkstra",
    ])

    # ------------------------------------------------------------------
    # SLIDE 6: IV. PROPOSED METHODOLOGY
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    _add_content_frame(s6)
    _add_slide_title(s6, "IV. Proposed Methodology")

    # Top row: 1 -> 2 -> 3 -> 4
    _add_pipeline_box(s6, 0.68, 1.30, 2.58, 1.38, NAVY, "1. Stop Selection", "Start & destination Bengaluru\nBMTC stops")
    _add_arrow(s6, 3.35, 1.87, "right")
    _add_pipeline_box(s6, 3.72, 1.30, 2.58, 1.38, NAVY, "2. BMTC Graph Load", "390 stops & 471 edges\nin Adjacency List")
    _add_arrow(s6, 6.39, 1.87, "right")
    _add_pipeline_box(s6, 6.76, 1.30, 2.58, 1.38, NAVY, "3. BFS Traversal", "FIFO Queue (deque)\nFewest stops, O(V + E)")
    _add_arrow(s6, 9.43, 1.87, "right")
    _add_pipeline_box(s6, 9.80, 1.30, 2.58, 1.38, MAROON, "4. Dijkstra Search", "Min-Heap (heapq)\nShortest km, O((V+E) log V)")

    # Down arrow from box 4 to box 5
    _add_arrow(s6, 10.97, 2.78, "down")

    # Bottom row: 7 <- 6 <- 5
    _add_pipeline_box(s6, 3.72, 3.16, 2.58, 1.38, MAROON, "7. Visualise & Compare", "Comparison table, SVG,\nLeaflet Map & Chart.js")
    _add_arrow(s6, 6.39, 3.73, "left")
    _add_pipeline_box(s6, 6.76, 3.16, 2.58, 1.38, NAVY, "6. Live Benchmark", "100+ trials using\ntime.perf_counter()")
    _add_arrow(s6, 9.43, 3.73, "left")
    _add_pipeline_box(s6, 9.80, 3.16, 2.58, 1.38, NAVY, "5. Path & Distance", "Parent pointers &\nsummed km segments")

    _add_rounded_card(s6, 0.72, 4.86, 5.75, 1.92, "Why Adjacency List?", [
        "O(V + E) memory vs O(V\u00b2) matrix for sparse road networks",
        "Fast neighbor iteration during BFS & Dijkstra execution",
    ])
    _add_rounded_card(s6, 6.86, 4.86, 5.75, 1.92, "Modules", [
        "bus_data.py \u2192 graph.py \u2192 algorithms.py \u2192 benchmark.py",
        "app.py (Flask API), static/js/main.js, static_adapter.js",
    ])

    # ------------------------------------------------------------------
    # SLIDE 7: V. ALGORITHM COMPARISON
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    _add_content_frame(s7)
    _add_slide_title(s7, "V. Algorithm Comparison")

    rows, cols = 3, 6
    table_shape = s7.shapes.add_table(rows, cols, Inches(0.66), Inches(1.22), Inches(12.0), Inches(1.85))
    tbl = table_shape.table
    col_widths = [Inches(2.15), Inches(1.85), Inches(1.85), Inches(2.15), Inches(2.25), Inches(1.75)]
    for i, w in enumerate(col_widths):
        tbl.columns[i].width = w

    headers = ["Algorithm", "Objective", "Data Structure", "Majestic \u2192 E-City", "Indiranagar \u2192 Whitefield", "Complexity"]
    data_rows = [
        ["BFS", "Fewest Stops", "FIFO Queue (deque)", "25 stops / 18.91 km", "30 stops / 16.48 km", "O(V + E)"],
        ["Dijkstra (Min-Heap)", "Shortest Distance", "Binary Heap (heapq)", "28 stops / 18.07 km", "33 stops / 15.00 km", "O((V+E) log V)"],
    ]

    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.font.name = FONT_NAME
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for r_idx, row_vals in enumerate(data_rows, start=1):
        bg = SOFT_PINK if r_idx == 2 else ICE_BLUE
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_NAME
            p.font.size = Pt(13)
            p.font.bold = (r_idx == 2 and c_idx == 0)
            p.font.color.rgb = DARK_TEXT

    # Bottom-left horizontal bar comparison (Avg Execution Time in microseconds, 100 trials)
    lbl_chart = s7.shapes.add_textbox(Inches(0.66), Inches(3.32), Inches(6.0), Inches(0.45))
    lp = lbl_chart.text_frame.paragraphs[0]
    lp.text = "Avg Execution Time: Majestic \u2192 Electronic City (100 trials)"
    lp.font.name = FONT_NAME
    lp.font.size = Pt(15)
    lp.font.bold = True
    lp.font.color.rgb = NAVY

    bar_specs = [
        ("BFS (Fewest Stops)", 4.08, 1.35, NAVY, "358.6 \u00b5s"),
        ("Dijkstra (Shortest km)", 4.92, 4.10, MAROON, "1397.8 \u00b5s"),
        ("BFS (Indiranagar \u2192 WF)", 5.76, 1.55, NAVY, "413.1 \u00b5s"),
    ]
    for label, y_top, bar_w, color, val_txt in bar_specs:
        lbox = s7.shapes.add_textbox(Inches(0.66), Inches(y_top), Inches(2.0), Inches(0.45))
        ltf = lbox.text_frame
        ltf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = ltf.paragraphs[0]
        p.text = label
        p.font.name = FONT_NAME
        p.font.size = Pt(12)
        p.font.color.rgb = DARK_TEXT

        track = s7.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2.75), Inches(y_top + 0.03), Inches(4.35), Inches(0.40))
        track.fill.solid()
        track.fill.fore_color.rgb = ICE_BLUE
        track.line.fill.background()

        bar = s7.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2.75), Inches(y_top + 0.03), Inches(bar_w), Inches(0.40))
        bar.fill.solid()
        bar.fill.fore_color.rgb = color
        bar.line.fill.background()
        btf = bar.text_frame
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = btf.paragraphs[0]
        bp.alignment = PP_ALIGN.RIGHT
        bp.text = val_txt
        bp.font.name = FONT_NAME
        bp.font.size = Pt(11)
        bp.font.bold = True
        bp.font.color.rgb = WHITE

    # Bottom-right highlight card (Navy rounded rectangle matching Slide 7)
    hi = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.45), Inches(3.48), Inches(5.15), Inches(3.12))
    hi.adjustments[0] = 0.14
    hi.fill.solid()
    hi.fill.fore_color.rgb = NAVY
    hi.line.fill.background()

    htb = s7.shapes.add_textbox(Inches(7.78), Inches(3.82), Inches(4.5), Inches(2.55))
    htf = htb.text_frame
    htf.word_wrap = True
    for text, sz, bold, space in [
        ("Key Trade-Off Finding", 15, True, 4),
        ("Dijkstra Saves Distance", 22, True, 4),
        ("1.48 km shorter", 28, True, 8),
        ("On Indiranagar \u2192 Whitefield (14.999 km vs 16.478 km), while BFS reduces stops by 3 hops and executes ~3.9x faster on Majestic \u2192 E-City.", 13, False, 0),
    ]:
        p = htf.paragraphs[0] if text == "Key Trade-Off Finding" else htf.add_paragraph()
        p.text = text
        p.font.name = FONT_NAME
        p.font.size = Pt(sz)
        p.font.bold = bold
        p.font.color.rgb = WHITE
        p.space_after = Pt(space)

    # ------------------------------------------------------------------
    # SLIDE 8: VI. CONCLUSION
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    _add_content_frame(s8)
    _add_slide_title(s8, "VI. Conclusion")

    conc_tb = s8.shapes.add_textbox(Inches(0.72), Inches(1.42), Inches(11.8), Inches(4.8))
    ctf = conc_tb.text_frame
    ctf.word_wrap = True
    conclusions = [
        "The City Bus Route Optimiser successfully models Bengaluru's BMTC bus network (390 stops, 471 edges, 25 routes) using an O(V + E) Adjacency List.",
        "Breadth-First Search (BFS) reliably finds the route with the fewest intermediate stops, while Dijkstra's Algorithm guarantees the minimum total road distance in kilometres.",
        "Empirical benchmarking with time.perf_counter() confirms BFS runs faster per query due to O(V + E) queue operations, whereas Dijkstra incurs O(log V) min-heap overhead for optimal weighted routing.",
        "The Black & Blue Glassmorphism web interface provides searchable stop pickers, vertical transit timelines, SVG Graph View, Leaflet Maps, Network Management, and Chart.js analytics.",
        "Overall, the project bridges DSA II graph theory with real-world public transit route optimisation and is deployed via GitHub and GitHub Pages.",
    ]
    for idx, line in enumerate(conclusions):
        p = ctf.paragraphs[0] if idx == 0 else ctf.add_paragraph()
        p.text = f"\u2022   {line}"
        p.font.name = FONT_NAME
        p.font.size = Pt(16.5)
        p.font.color.rgb = DARK_TEXT
        p.space_after = Pt(16)

    # ------------------------------------------------------------------
    # SLIDE 9: THANK YOU
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    if logo_img.exists():
        s9.shapes.add_picture(str(logo_img), Inches(3.85), Inches(0.72), width=Inches(5.6))
        sub9 = s9.shapes.add_textbox(Inches(2.35), Inches(1.75), Inches(8.6), Inches(0.8))
        stf9 = sub9.text_frame
        sp1 = stf9.paragraphs[0]
        sp1.alignment = PP_ALIGN.CENTER
        sp1.text = "Department of Computer Science and Engineering"
        sp1.font.name = FONT_NAME
        sp1.font.size = Pt(17)
        sp1.font.bold = True
        sp1.font.color.rgb = DARK_TEXT
        sp2 = stf9.add_paragraph()
        sp2.alignment = PP_ALIGN.CENTER
        sp2.text = "Alliance School of Advanced Computing"
        sp2.font.name = FONT_NAME
        sp2.font.size = Pt(16)
        sp2.font.bold = True
        sp2.font.color.rgb = DARK_TEXT
    else:
        _add_alliance_brand(s9, left=2.35, top=0.72, centered=True)
        dept_tb = s9.shapes.add_textbox(Inches(2.35), Inches(1.88), Inches(8.6), Inches(0.65))
        dtf = dept_tb.text_frame
        dp1 = dtf.paragraphs[0]
        dp1.alignment = PP_ALIGN.CENTER
        dp1.text = "Department of Computer Science and Engineering"
        dp1.font.name = FONT_NAME
        dp1.font.size = Pt(17)
        dp1.font.bold = True
        dp1.font.color.rgb = DARK_TEXT

    # Left navy bar & Right red bar flanking THANK YOU
    lbar = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(3.68), Inches(2.25), Inches(0.16))
    lbar.fill.solid()
    lbar.fill.fore_color.rgb = NAVY
    lbar.line.fill.background()

    rbar = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(10.82), Inches(3.68), Inches(2.513), Inches(0.16))
    rbar.fill.solid()
    rbar.fill.fore_color.rgb = CRIMSON
    rbar.line.fill.background()

    ty_tb = s9.shapes.add_textbox(Inches(2.0), Inches(2.85), Inches(9.0), Inches(1.65))
    ty_tf = ty_tb.text_frame
    typ = ty_tf.paragraphs[0]
    typ.alignment = PP_ALIGN.CENTER
    r_th = typ.add_run()
    r_th.text = "THANK "
    r_th.font.name = FONT_NAME
    r_th.font.size = Pt(82)
    r_th.font.bold = True
    r_th.font.color.rgb = NAVY
    r_you = typ.add_run()
    r_you.text = "YOU"
    r_you.font.name = FONT_NAME
    r_you.font.size = Pt(82)
    r_you.font.bold = True
    r_you.font.color.rgb = CRIMSON

    pres9 = s9.shapes.add_textbox(Inches(2.35), Inches(4.82), Inches(8.6), Inches(1.4))
    p9tf = pres9.text_frame
    p9h = p9tf.paragraphs[0]
    p9h.alignment = PP_ALIGN.CENTER
    p9h.text = "Presented by"
    p9h.font.name = FONT_NAME
    p9h.font.size = Pt(16)
    p9h.font.bold = True
    p9h.font.color.rgb = DARK_TEXT
    p9h.space_after = Pt(8)

    p9m = p9tf.add_paragraph()
    p9m.alignment = PP_ALIGN.CENTER
    p9m.text = "Akshay Penumarthi   \u2022   Abhishek (Abhishek5426)"
    p9m.font.name = FONT_NAME
    p9m.font.size = Pt(17)
    p9m.font.bold = True
    p9m.font.color.rgb = NAVY

    p9m2 = p9tf.add_paragraph()
    p9m2.alignment = PP_ALIGN.CENTER
    p9m2.text = "Kumar Bidari (kumarbidari)   \u2022   U Krushnamoorthy (krishnamurthyu)"
    p9m2.font.name = FONT_NAME
    p9m2.font.size = Pt(17)
    p9m2.font.bold = True
    p9m2.font.color.rgb = NAVY

    foot9 = s9.shapes.add_textbox(Inches(1.2), Inches(6.75), Inches(10.9), Inches(0.4))
    f9p = foot9.text_frame.paragraphs[0]
    f9p.alignment = PP_ALIGN.CENTER
    f9p.text = "\u00a9ASAC \u2014 Alliance University, 2026. All rights reserved. Unauthorized reproduction or distribution is prohibited."
    f9p.font.name = FONT_NAME
    f9p.font.size = Pt(11.5)
    f9p.font.color.rgb = MUTED_TEXT

    prs.save(output_path)
    tmp_backdrop = output_path.parent / "_title_backdrop.png"
    if tmp_backdrop.exists():
        tmp_backdrop.unlink()
    print(f"Generated {len(prs.slides)} slides -> {output_path}")


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "docs" / "City_Bus_Route_Optimiser_Presentation.pptx"
    build_presentation(out)
