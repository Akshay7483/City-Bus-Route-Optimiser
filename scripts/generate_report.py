"""Generate the Alliance University formatted Project Report (.docx)
for City Bus Route Optimiser (DSA II).
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor


FONT_NAME = "Times New Roman"
BLACK = RGBColor(0, 0, 0)


def _set_run_font(run, size_pt: float = 12, bold: bool = False, italic: bool = False) -> None:
    run.font.name = FONT_NAME
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = BLACK
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), FONT_NAME)
    rFonts.set(qn("w:hAnsi"), FONT_NAME)
    rFonts.set(qn("w:cs"), FONT_NAME)


def _add_para(
    doc: Document,
    text: str = "",
    size: float = 12,
    bold: bool = False,
    italic: bool = False,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_before: float = 0,
    space_after: float = 8,
    line_spacing: float = 1.5,
):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line_spacing
    if text:
        r = p.add_run(text)
        _set_run_font(r, size_pt=size, bold=bold, italic=italic)
    return p


def _add_bullet(doc: Document, text: str, numbered_prefix: str | None = None) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Inches(0.35)
    pf.first_line_indent = Inches(-0.18)
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.45
    prefix = numbered_prefix if numbered_prefix is not None else "\u2022  "
    r = p.add_run(f"{prefix}{text}")
    _set_run_font(r, size_pt=12)


def _add_bookmark(paragraph, name: str, bm_id: int) -> None:
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bm_id))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bm_id))
    paragraph._p.insert(0, start)
    paragraph._p.append(end)


def _add_pageref_field(paragraph, bookmark_name: str) -> None:
    fldSimple = OxmlElement("w:fldSimple")
    fldSimple.set(qn("w:instr"), f"PAGEREF {bookmark_name} \\h")
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), FONT_NAME)
    rFonts.set(qn("w:hAnsi"), FONT_NAME)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "24")
    rPr.append(rFonts)
    rPr.append(sz)
    r.append(rPr)
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fldSimple.append(r)
    paragraph._p.append(fldSimple)


def _add_page_number_footer(section) -> None:
    section.different_first_page_header_footer = True
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), FONT_NAME)
    rFonts.set(qn("w:hAnsi"), FONT_NAME)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "22")
    rPr.append(rFonts)
    rPr.append(sz)
    r.append(rPr)
    t = OxmlElement("w:t")
    t.text = ""
    r.append(t)
    fld.append(r)
    p._p.append(fld)


def _remove_table_borders(table) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/>'
        '<w:bottom w:val="none"/><w:right w:val="none"/>'
        '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def _set_cell_borders(table) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:color="94A3B8"/>'
        '<w:left w:val="single" w:sz="6" w:color="94A3B8"/>'
        '<w:bottom w:val="single" w:sz="6" w:color="94A3B8"/>'
        '<w:right w:val="single" w:sz="6" w:color="94A3B8"/>'
        '<w:insideH w:val="single" w:sz="4" w:color="CBD5E1"/>'
        '<w:insideV w:val="single" w:sz="4" w:color="CBD5E1"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def build_report(output_docx: Path) -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.27)   # A4 width
    section.page_height = Inches(11.69) # A4 height
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    _add_page_number_footer(section)

    normal = doc.styles["Normal"]
    normal.font.name = FONT_NAME
    normal.font.size = Pt(12)

    bm_counter = 1

    def heading_center(text: str, size: float = 14, space_after: float = 12, bookmark: str | None = None):
        nonlocal bm_counter
        p = _add_para(doc, text, size=size, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=space_after, line_spacing=1.25)
        if bookmark:
            _add_bookmark(p, bookmark, bm_counter)
            bm_counter += 1
        return p

    def chapter_title(ch_num: int, ch_name: str, bookmark: str):
        nonlocal bm_counter
        p1 = _add_para(doc, f"CHAPTER {ch_num}", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=8, line_spacing=1.2)
        _add_bookmark(p1, bookmark, bm_counter)
        bm_counter += 1
        _add_para(doc, ch_name.upper(), size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, line_spacing=1.2)

    def sec_heading(text: str, bookmark: str | None = None, size: float = 12.5):
        nonlocal bm_counter
        p = _add_para(doc, text, size=size, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=10, space_after=6, line_spacing=1.3)
        if bookmark:
            _add_bookmark(p, bookmark, bm_counter)
            bm_counter += 1
        return p

    # ==================================================================
    # PAGE 1: TITLE PAGE
    # ==================================================================
    _add_para(doc, "PROJECT REPORT", size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=12, space_after=8)
    _add_para(doc, "ON", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
    _add_para(doc, "City Bus Route Optimiser", size=15, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)

    for line, sz, bld, sa in [
        ("A Project Report submitted to", 12, False, 4),
        ("Alliance University, Bengaluru", 12, False, 4),
        ("For the award of the degree of", 12, False, 10),
        ("BACHELOR OF TECHNOLOGY", 14, True, 4),
        ("in", 12, False, 4),
        ("COMPUTER SCIENCE AND ENGINEERING", 13, True, 18),
        ("Submitted by", 12, False, 8),
    ]:
        _add_para(doc, line, size=sz, bold=bld, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=sa, line_spacing=1.2)

    sub_tbl = doc.add_table(rows=4, cols=2)
    sub_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _remove_table_borders(sub_tbl)
    team = [
        ("Akshay Penumarthi", "2023BCSE07AED579"),
        ("Abhishek N Benni", "2023BCSE07AED602"),
        ("Kumar R Bidari", "2023BCSE07AED576"),
        ("U Krushnamoorthy", "2023BCSE07AED603"),
    ]
    for idx, (name, reg) in enumerate(team):
        c0, c1 = sub_tbl.rows[idx].cells
        c0.width = Inches(3.2)
        c1.width = Inches(2.2)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(4)
        _set_run_font(p0.add_run(name), size_pt=12)
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.paragraph_format.space_after = Pt(4)
        _set_run_font(p1.add_run(reg), size_pt=12)

    _add_para(doc, "Under the Supervision of", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=16, space_after=6, line_spacing=1.2)
    _add_para(doc, "Ashok Sarabu", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, line_spacing=1.2)
    _add_para(doc, "Assistant Professor, Dept. of CSE", size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=22, line_spacing=1.2)

    for line, sz, bld in [
        ("ALLIANCE UNIVERSITY", 13, True),
        ("NAAC GRADE A+ ACCREDITED UNIVERSITY", 11.5, False),
        ("ALLIANCE SCHOOL OF ADVANCED COMPUTING", 11.5, False),
        ("ALLIANCE UNIVERSITY \u2013 BENGALURU", 11.5, False),
        ("DECEMBER 2026", 11.5, False),
    ]:
        _add_para(doc, line, size=sz, bold=bld, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, line_spacing=1.2)

    doc.add_page_break()

    # ==================================================================
    # PAGE 2: CERTIFICATE
    # ==================================================================
    _add_para(doc, "COMPUTER SCIENCE AND ENGINEERING", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, line_spacing=1.2)
    _add_para(doc, "ALLIANCE SCHOOL OF ADVANCED COMPUTING", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=14, line_spacing=1.2)
    heading_center("CERTIFICATE", size=14, space_after=16, bookmark="bm_certificate")

    _add_para(
        doc,
        "This is to certify that the project work entitled \u201cCity Bus Route Optimiser: Comparative Analysis of "
        "Breadth-First Search and Dijkstra\u2019s Algorithm on Bengaluru BMTC Network\u201d submitted by the students "
        "listed below in partial fulfilment of the requirements for the award of the degree of Bachelor of Technology "
        "in Computer Science and Engineering, Alliance University, is a bona fide project work carried out under our "
        "supervision and guidance during the academic year 2026\u20132027."
    )
    _add_para(
        doc,
        "The report embodies the work undertaken by the students. To the best of our knowledge, the work presented "
        "herein has not been submitted, in whole or in part, for the award of any other degree or qualification.",
        space_after=28,
    )

    for name, role1, role2, org in [
        ("Ashok Sarabu", "Assistant Professor, Dept. of CSE", "Supervisor", "Alliance School of Advanced Computing"),
        ("Dr. Ramalakshmi K", "Professor and HOD, Dept. of CSE", "Head of Department", "Alliance School of Advanced Computing"),
    ]:
        _add_para(doc, name, size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=12, space_after=2, line_spacing=1.2)
        _add_para(doc, role1, size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2, line_spacing=1.2)
        _add_para(doc, role2, size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2, line_spacing=1.2)
        _add_para(doc, org, size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=14, line_spacing=1.2)

    doc.add_page_break()

    # ==================================================================
    # PAGE 3: DECLARATION
    # ==================================================================
    heading_center("DECLARATION", size=14, space_after=16, bookmark="bm_declaration")

    _add_para(
        doc,
        "We hereby declare that the project entitled \u201cCity Bus Route Optimiser\u201d is submitted in partial "
        "fulfilment of the requirements for the award of the Bachelor of Technology degree in Computer Science and "
        "Engineering at Alliance University, Bengaluru."
    )
    _add_para(
        doc,
        "We confirm that this report represents the work undertaken by our project team under the supervision of "
        "Ashok Sarabu. The design, analysis and implementation activities it describes are presented to the best of "
        "our knowledge. Any external ideas, datasets, tools or publications used are acknowledged in the references. "
        "We further declare that this work has not been submitted for the award of another degree or qualification.",
        space_after=20,
    )

    dec_tbl = doc.add_table(rows=5, cols=3)
    dec_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _remove_table_borders(dec_tbl)
    dec_headers = ["Student Name", "University Registration Number", "Signature"]
    for j, h in enumerate(dec_headers):
        c = dec_tbl.rows[0].cells[j]
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(6)
        _set_run_font(p.add_run(h), size_pt=12, bold=True)
    for idx, (name, reg) in enumerate(team, start=1):
        c0, c1, c2 = dec_tbl.rows[idx].cells
        c0.width = Inches(2.4)
        c1.width = Inches(2.5)
        c2.width = Inches(1.3)
        for cell, val in ((c0, name), (c1, reg), (c2, "")):
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(6)
            _set_run_font(p.add_run(val), size_pt=12)

    doc.add_page_break()

    # ==================================================================
    # PAGE 4: ACKNOWLEDGEMENT
    # ==================================================================
    heading_center("ACKNOWLEDGEMENT", size=14, space_after=16, bookmark="bm_ack")
    _add_para(
        doc,
        "We thank Alliance University and the Alliance School of Advanced Computing for the academic environment and "
        "resources that made this Data Structures and Algorithms II (DSA II) project possible. The laboratories, "
        "computing facilities and library access provided a solid foundation for both the theoretical study and the "
        "practical implementation of the system. We thank our project guide, Ashok Sarabu, for his consistent guidance, "
        "constructive feedback and support throughout the stages of problem definition, graph modelling, algorithm "
        "implementation, dataset integration and evaluation. His suggestions helped us refine the technical approach "
        "and keep the project focused on measurable algorithmic outcomes. We are also grateful to the Head of Department, "
        "Dr. Ramalakshmi K, the program coordinators and the faculty members of the Computer Science and Engineering "
        "department for their academic support, encouragement and the resources this project required. Thanks to our "
        "teammates, whose discussions, shared coding effort, testing and mutual review of results shaped the final "
        "system. The collaborative process of implementing graph algorithms from scratch, validating Bengaluru BMTC "
        "corridors and building the interactive web interface was a valuable learning experience."
    )
    _add_para(
        doc,
        "Finally, we thank our families and friends for their patience and encouragement during the weeks of work "
        "that went into this project.",
        space_after=24,
    )
    _add_para(doc, "Department: Computer Science and Engineering", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
    _add_para(doc, "College Name: Alliance University", align=WD_ALIGN_PARAGRAPH.LEFT)

    doc.add_page_break()

    # ==================================================================
    # PAGE 5: PREFACE
    # ==================================================================
    heading_center("PREFACE", size=14, space_after=16, bookmark="bm_preface")
    _add_para(
        doc,
        "Urban public transportation relies on interconnected bus stops and road networks where commuters frequently "
        "face a practical routing trade-off. Some passengers prefer taking an express route with the fewest intermediate "
        "stops, whereas others prefer the shortest total travel distance in kilometres even if it passes through more "
        "local stops. Conventional transit applications rarely explain the algorithmic decision behind these two "
        "competing objectives or expose how graph data structures operate underneath."
    )
    _add_para(
        doc,
        "This project bridges Data Structures and Algorithms II (DSA II) theory and real-world urban transit by "
        "modelling Bengaluru\u2019s Metropolitan Transport Corporation (BMTC) bus network as an undirected weighted graph "
        "stored via an Adjacency List. Both Breadth-First Search (BFS) and Dijkstra\u2019s Algorithm are implemented "
        "manually in Python without external graph libraries, allowing side-by-side comparison of minimum-stop and "
        "minimum-distance routes alongside real execution-time benchmarks measured with time.perf_counter()."
    )
    _add_para(
        doc,
        "The complete engine is packaged inside a Flask web application featuring a Black & Blue Glassmorphism UI, "
        "searchable stop pickers, vertical transit timelines, interactive SVG and Leaflet visualisations, network "
        "management tools, and Chart.js performance analytics. We hope this work serves as an intuitive, reproducible "
        "demonstration of how data structures and traversal choices directly shape real-world routing outcomes."
    )

    doc.add_page_break()

    # ==================================================================
    # PAGE 6: ABSTRACT
    # ==================================================================
    heading_center("ABSTRACT", size=14, space_after=16, bookmark="bm_abstract")
    _add_para(
        doc,
        "Finding an optimal bus route across a metropolitan city depends on whether the commuter optimises for "
        "the fewest intermediate stops or the shortest total road distance. Many existing routing interfaces operate "
        "as black boxes without demonstrating the graph representation or algorithmic trade-offs involved. This "
        "project presents the City Bus Route Optimiser, an end-to-end DSA II web application that models real "
        "Bengaluru BMTC transit data as an undirected weighted graph using an Adjacency List and compares manual "
        "implementations of Breadth-First Search (BFS) and Dijkstra\u2019s Algorithm."
    )
    _add_para(
        doc,
        "Using the publicly available Vonter/bmtc-gtfs dataset (version 20261204, sourced from Namma BMTC 2.0), "
        "a connected 25-route Bengaluru trunk network comprising 390 canonical bus stops and 471 consecutive "
        "weighted edges is extracted with actual GTFS shape_dist_traveled distances in kilometres. BFS uses a FIFO "
        "queue (collections.deque) to guarantee minimum-hop paths in O(V + E) time, while Dijkstra\u2019s Algorithm uses "
        "a binary min-heap (heapq) to guarantee minimum-distance paths in O((V + E) log V) time. Empirical evaluation "
        "across six major Bengaluru corridors over 100 trials shows clear route divergence: for Kempegowda Bus Station "
        "(Majestic) to Electronic City, BFS finds a 25-stop route covering 18.907 km in 308.34 \u00b5s on average, whereas "
        "Dijkstra finds a 28-stop route covering 18.069 km in 1418.68 \u00b5s, saving 0.838 km. On Indiranagar to "
        "Whitefield, Dijkstra saves 1.479 km (14.999 km vs 16.478 km)."
    )
    _add_para(
        doc,
        "The system is delivered through a modular Python and Flask web application with a Black & Blue Glassmorphism "
        "interface featuring searchable stop comboboxes, dual SVG and Leaflet.js visualisations, dynamic network "
        "management, Chart.js performance charts, and a static GitHub Pages browser deployment."
    )

    doc.add_page_break()

    # ==================================================================
    # PAGES 7-8: TABLE OF CONTENTS (Real Word PAGEREF fields)
    # ==================================================================
    heading_center("TABLE OF CONTENTS", size=14, space_after=14)
    toc_entries = [
        ("Certificate", "bm_certificate", 0, False),
        ("Declaration", "bm_declaration", 0, False),
        ("Acknowledgement", "bm_ack", 0, False),
        ("Preface", "bm_preface", 0, False),
        ("Abstract", "bm_abstract", 0, False),
        ("Chapter 1 \u2013 Introduction", "bm_ch1", 0, True),
        ("1.1 Background", "bm_1_1", 0.3, False),
        ("1.2 Problem Statement", "bm_1_2", 0.3, False),
        ("1.3 Objectives", "bm_1_3", 0.3, False),
        ("1.4 Scope", "bm_1_4", 0.3, False),
        ("Chapter 2 \u2013 Literature Review", "bm_ch2", 0, True),
        ("2.1 Existing Approaches", "bm_2_1", 0.3, False),
        ("2.2 Research Review", "bm_2_2", 0.3, False),
        ("2.3 Gap Analysis", "bm_2_3", 0.3, False),
        ("Chapter 3 \u2013 System Analysis and Design", "bm_ch3", 0, True),
        ("3.1 System Architecture", "bm_3_1", 0.3, False),
        ("3.2 Workflow Description", "bm_3_2", 0.3, False),
        ("3.3 System Design", "bm_3_3", 0.3, False),
        ("3.4 Module Description", "bm_3_4", 0.3, False),
        ("Chapter 4 \u2013 Implementation Plan and Technologies", "bm_ch4", 0, True),
        ("4.1 Technologies Involved", "bm_4_1", 0.3, False),
        ("4.2 Algorithms and Models", "bm_4_2", 0.3, False),
        ("4.3 Working of the System", "bm_4_3", 0.3, False),
        ("Chapter 5 \u2013 Results and Discussion", "bm_ch5", 0, True),
        ("5.1 Outputs", "bm_5_1", 0.3, False),
        ("5.2 Performance Analysis", "bm_5_2", 0.3, False),
        ("5.3 Comparison and Observations", "bm_5_3", 0.3, False),
        ("Chapter 6 \u2013 Conclusion and Future Scope", "bm_ch6", 0, True),
        ("6.1 Conclusion", "bm_6_1", 0.3, False),
        ("6.2 Future Scope", "bm_6_2", 0.3, False),
        ("References and Bibliography", "bm_refs", 0, True),
    ]

    toc_tbl = doc.add_table(rows=len(toc_entries), cols=2)
    toc_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _remove_table_borders(toc_tbl)
    for idx, (label, bm, indent, is_bold) in enumerate(toc_entries):
        c0, c1 = toc_tbl.rows[idx].cells
        c0.width = Inches(5.4)
        c1.width = Inches(0.85)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.left_indent = Inches(indent)
        p0.paragraph_format.space_after = Pt(2)
        p0.paragraph_format.line_spacing = 1.15
        _set_run_font(p0.add_run(label), size_pt=11.5, bold=is_bold)

        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.paragraph_format.space_after = Pt(2)
        p1.paragraph_format.line_spacing = 1.15
        _add_pageref_field(p1, bm)

    doc.add_page_break()

    # ==================================================================
    # CHAPTER 1: INTRODUCTION
    # ==================================================================
    chapter_title(1, "Introduction", "bm_ch1")
    sec_heading("1.1 Background", "bm_1_1")
    _add_para(
        doc,
        "Graph theory forms the mathematical backbone of modern transportation and navigation software. Whenever a "
        "commuter boards a city bus, the underlying road network can be modelled as a graph in which bus stops are "
        "vertices and direct road links between consecutive stops are edges annotated with physical distances in "
        "kilometres. In Data Structures and Algorithms II (DSA II), shortest-path algorithms reveal a crucial insight: "
        "two different traversal strategies applied to the exact same weighted graph can produce completely different "
        "paths depending on whether edge count or cumulative edge weight is being minimised."
    )
    _add_para(
        doc,
        "Bengaluru, served by the Bengaluru Metropolitan Transport Corporation (BMTC), operates thousands of bus "
        "stops across radial corridors, ring roads, and expressways. Express routes often skip smaller neighbourhood "
        "stops while taking longer outer bypasses, whereas local corridors pass through more intermediate stops along "
        "tighter urban roads. Commuters therefore face a practical choice between fewer stops and shorter travel "
        "distance. By implementing both Breadth-First Search (BFS) and Dijkstra\u2019s Algorithm from scratch over real "
        "BMTC data, this project makes those algorithmic trade-offs transparent and measurable."
    )

    sec_heading("1.2 Problem Statement", "bm_1_2")
    _add_para(
        doc,
        "Given a real city bus transportation network of bus stops and consecutive weighted road connections, there is "
        "a need for an educational yet practical system that satisfies the following requirements:"
    )
    for b in [
        "Represent the bus network efficiently in memory using an Adjacency List rather than an O(V\u00b2) Adjacency Matrix.",
        "Implement BFS manually to compute the minimum-stop (minimum-edge) route between any two stops.",
        "Implement Dijkstra\u2019s Algorithm manually using a binary min-heap to compute the minimum-distance (km) route.",
        "Measure genuine execution time across repeated trials using time.perf_counter() rather than quoting hardcoded estimates.",
        "Provide an interactive web interface with route visualisations, network editing, and clear handling of identical or disconnected stops.",
    ]:
        _add_bullet(doc, b)

    sec_heading("1.3 Objectives", "bm_1_3")
    for idx, obj in enumerate([
        "Extract and verify a connected Bengaluru BMTC transit dataset containing stop coordinates, route numbers, and consecutive distances.",
        "Build a modular BusGraph class in Python backed by an Adjacency List supporting O(V + E) space and dynamic stop/edge additions.",
        "Implement bfs_shortest_stops() and dijkstra_shortest_distance() completely from scratch without third-party graph libraries.",
        "Benchmark both algorithms over configurable trial counts (50 to 500 trials) using Python\u2019s time.perf_counter().",
        "Present routes, comparison tables, dual SVG/Leaflet visualisations, and Chart.js charts inside a Flask web application.",
        "Verify all algorithms, edge cases, and REST endpoints through an automated pytest suite.",
    ], start=1):
        _add_bullet(doc, obj, numbered_prefix=f"{idx}. ")

    sec_heading("1.4 Scope", "bm_1_4")
    _add_para(
        doc,
        "The project uses a curated 25-route trunk subset (390 stops, 471 connections) extracted from the public "
        "Vonter/bmtc-gtfs feed so that browser dropdowns, Adjacency List inspection, and SVG/Map rendering stay responsive. "
        "Road segments are modelled as undirected weighted edges using static GTFS shape_dist_traveled distances; "
        "real-time bus GPS positions, traffic delays, and time-dependent timetables are outside the current scope."
    )

    doc.add_page_break()

    # ==================================================================
    # CHAPTER 2: LITERATURE REVIEW
    # ==================================================================
    chapter_title(2, "Literature Review", "bm_ch2")
    sec_heading("2.1 Existing Approaches", "bm_2_1")
    _add_para(
        doc,
        "Classical shortest-path routing builds upon foundational graph traversal algorithms documented in Cormen et al. "
        "(CLRS) and Sedgewick & Wayne. Unweighted graphs rely on Breadth-First Search (BFS), which expands vertices in "
        "concentric hop layers via a First-In-First-Out (FIFO) queue and discovers the minimum-edge path in O(V + E) time. "
        "Weighted networks with non-negative edge costs rely on Dijkstra\u2019s greedy relaxation algorithm, which maintains a "
        "min-priority queue to settle the lowest-cost vertex first in O((V + E) log V) time when backed by a binary heap."
    )
    _add_para(
        doc,
        "Commercial navigation platforms (such as Google Maps or dedicated GTFS trip planners like OpenTripPlanner) "
        "use contraction hierarchies, RAPTOR, or A* heuristics over massive transit graphs. While highly scalable, these "
        "systems act as opaque black boxes for computer science students studying DSA II and hide the underlying "
        "Adjacency List operations and heap relaxations."
    )

    sec_heading("2.2 Research Review", "bm_2_2")
    _add_para(
        doc,
        "Prior open-transit initiatives in Bengaluru—such as DataMeet\u2019s BMTC open-data discussions and the community-maintained "
        "Vonter/bmtc-gtfs repository—demonstrate the value of converting Namma BMTC transit feeds into standardized GTFS tables "
        "(stops.txt, routes.txt, trips.txt, and stop_times.txt). Crucially, GTFS stop_times.txt includes shape_dist_traveled "
        "values along actual road geometry, enabling accurate consecutive stop distances rather than naive straight-line "
        "Haversine approximations between arbitrary stops."
    )
    _add_para(
        doc,
        "Academic visualizations of graph algorithms frequently rely on small synthetic 8-to-15 node toy graphs, which fail "
        "to demonstrate real-world path divergence on realistic city corridors. Combining real BMTC route topologies with "
        "from-scratch Python implementations bridges this gap effectively."
    )

    sec_heading("2.3 Gap Analysis", "bm_2_3")
    _add_para(doc, "Reviewing existing transit tools and academic demos highlighted three key gaps:")
    for b in [
        "Lack of Side-by-Side Objective Comparison: Most tools return a single route without comparing minimum stops (BFS) against minimum distance (Dijkstra) on the exact same start and destination.",
        "Hidden Data Structures: Commercial planners do not expose the Adjacency List, FIFO level traversal logs, or min-heap relaxation steps needed for DSA II learning.",
        "Hardcoded Complexity Claims: Many student demos quote O(V + E) and O((V + E) log V) theoretically without measuring live execution times across repeated trials.",
    ]:
        _add_bullet(doc, b)

    doc.add_page_break()

    # ==================================================================
    # CHAPTER 3: SYSTEM ANALYSIS AND DESIGN
    # ==================================================================
    chapter_title(3, "System Analysis and Design", "bm_ch3")
    sec_heading("3.1 System Architecture", "bm_3_1")

    assets_dir = Path(__file__).resolve().parent / "assets"
    arch_img = assets_dir / "architecture_diagram.png"
    if arch_img.exists():
        p_img = _add_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=8)
        p_img.add_run().add_picture(str(arch_img), width=Inches(5.4))
        _add_para(doc, "Figure 3.1: Layered System Architecture of City Bus Route Optimiser", size=10.5, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    _add_para(
        doc,
        "The architecture follows a strict separation of concerns across four layers: Data Layer (bus_data.py and "
        "data/bmtc_network.json), Graph Layer (BusGraph in graph.py), Algorithm & Benchmark Layer (algorithms.py and "
        "benchmark.py), and Web Presentation Layer (Flask app.py, HTML5/CSS3 Glassmorphism UI, and JavaScript visualisers)."
    )

    sec_heading("3.2 Workflow Description", "bm_3_2")
    for idx, step in enumerate([
        "At startup, bus_data.py loads data/bmtc_network.json containing 390 verified BMTC stops, 471 edges, and 25 routes into BusGraph.",
        "The user searches and selects a starting stop and destination stop via the searchable comboboxes in the browser.",
        "The frontend sends a POST /api/route JSON request specifying source, destination, and trial count (default 100).",
        "benchmark.py executes bfs_shortest_stops() and dijkstra_shortest_distance() N times, recording timings with time.perf_counter().",
        "Flask returns both routes, hop segments, traversal logs, the 6-row comparison table, and timing statistics.",
        "main.js renders vertical transit timelines, updates the SVG Graph View and Leaflet Map, and plots Chart.js analytics.",
    ], start=1):
        _add_bullet(doc, step, numbered_prefix=f"{idx}. ")

    sec_heading("3.3 System Design", "bm_3_3")
    sec_heading("3.3.1 Design Approach", size=12)
    _add_para(
        doc,
        "A modular design ensures that swapping the city dataset requires touching only bus_data.py without modifying "
        "graph.py or algorithms.py. Graph operations validate inputs defensively (rejecting self-loops, duplicate edges, "
        "and non-positive weights). Additionally, static/js/static_adapter.js allows the exact same UI to run statically "
        "on GitHub Pages when no Python server is present."
    )
    sec_heading("3.3.2 Data Design", size=12)
    _add_para(
        doc,
        "Each bus stop vertex stores {id, gtfs_stop_id, name, lat, lng, zone}. The Adjacency List self.adj maps each "
        "stop_id to a list of (neighbor_id, distance_km) tuples, while self.edge_routes preserves BMTC route numbers "
        "for each undirected edge pair. Multi-platform terminals sharing an identical stop_name are consolidated so "
        "inter-route transfers happen naturally at hubs such as Kempegowda Bus Station (Majestic/KBS) and Central Silk Board."
    )

    sec_heading("3.4 Module Description", "bm_3_4")
    for m_title, m_desc in [
        ("3.4.1 Data & Graph Module (bus_data.py, graph.py)",
         "Loads BMTC stops and edges from JSON, enforces graph integrity, supports stop search, and exposes adjacency views."),
        ("3.4.2 Routing Algorithms Module (algorithms.py)",
         "Implements BFS (collections.deque) and Dijkstra (heapq) from scratch, reconstructing paths via parent pointers and recording step-by-step traces."),
        ("3.4.3 Benchmarking Module (benchmark.py)",
         "Measures average, minimum, maximum, and per-trial execution times using time.perf_counter() and builds comparison tables."),
        ("3.4.4 Flask Backend & Glassmorphism Frontend (app.py, templates/, static/)",
         "Exposes REST endpoints (/api/network, /api/stops, /api/connections, /api/route, /api/network/reset) and renders the 4-tab Black & Blue Glassmorphism UI."),
    ]:
        sec_heading(m_title, size=12)
        _add_para(doc, m_desc)

    doc.add_page_break()

    # ==================================================================
    # CHAPTER 4: IMPLEMENTATION PLAN AND TECHNOLOGIES
    # ==================================================================
    chapter_title(4, "Implementation Plan and Technologies", "bm_ch4")
    sec_heading("4.1 Technologies Involved", "bm_4_1")
    sec_heading("4.1.1 Software Tools", size=12)
    _add_para(
        doc,
        "Developed in Python 3.14 using Visual Studio Code, Git, and GitHub for version control and automated GitHub "
        "Pages CI/CD deployment (.github/workflows/deploy-pages.yml). Automated verification runs via pytest."
    )
    sec_heading("4.1.2 Hardware Requirements", size=12)
    _add_para(
        doc,
        "Any standard laptop or desktop with an Intel i5 / Ryzen 5 (or equivalent) processor, 4 GB RAM, and 50 MB of "
        "free storage runs the entire Flask server and BMTC graph in memory in milliseconds."
    )
    sec_heading("4.1.3 Frameworks and Libraries", size=12)
    _add_para(
        doc,
        "Flask 3.1 serves the backend and REST APIs. Python standard library modules (collections.deque, heapq, "
        "time.perf_counter, json) power all DSA logic with zero external graph dependencies. Frontend visualisations "
        "use HTML5, CSS3 (Black & Blue Glassmorphism), Vanilla JavaScript, Chart.js 4.4, and Leaflet.js 1.9."
    )

    sec_heading("4.2 Algorithms and Models", "bm_4_2")
    sec_heading("4.2.1 Overall Algorithm Description", "bm_4_2_1", size=12)
    _add_para(
        doc,
        "BFS initializes a FIFO queue with the source stop, tracks visited nodes and parent pointers, and terminates the "
        "moment the destination stop is dequeued, guaranteeing minimum edge count. Dijkstra initializes all distances to "
        "infinity (source = 0.0), pushes (0.0, source) onto a binary min-heap, repeatedly settles the closest unvisited stop, "
        "relaxes outgoing edges (if curr_dist + weight < dist[neighbor]), and terminates once the destination is popped."
    )
    sec_heading("4.2.2 Why Adjacency List Representation", size=12)
    _add_para(
        doc,
        "For 390 bus stops and 471 edges, an Adjacency Matrix would allocate 390 \u00d7 390 = 152,100 entries (99.4% empty), "
        "whereas an Adjacency List stores only existing connections in O(V + E) memory and accelerates neighbor loops."
    )
    sec_heading("4.2.3 Algorithm Choices and Rationale", size=12)
    _add_para(
        doc,
        "Because BMTC road distances are strictly positive, Dijkstra\u2019s greedy settlement property holds mathematically "
        "and guarantees the global shortest distance, while BFS provides an ideal unweighted baseline for fewest-stop routing."
    )

    sec_heading("4.3 Working of the System", "bm_4_3")
    sec_heading("4.3.1 Input Processing", size=12)
    _add_para(
        doc,
        "Selected stop IDs are normalized and validated against BusGraph.stops. Invalid or missing IDs raise ValueError "
        "and return HTTP 400 JSON errors; identical source and destination stops short-circuit cleanly to 1 stop and 0.0 km."
    )
    sec_heading("4.3.2 Route Computation and Timing", size=12)
    _add_para(
        doc,
        "measure_algorithm() wraps each execution inside time.perf_counter() over N trials, computing microsecond averages "
        "alongside min/max bounds and the first 20 trial durations for stability plotting."
    )
    sec_heading("4.3.3 Output Generation", size=12)
    _add_para(
        doc,
        "The UI displays scrollable stop-by-stop timelines with BMTC route badges, the 6-row Algorithm Comparison table, "
        "Focus-Route/Full-City SVG topology, Leaflet geographic maps, and Chart.js charts."
    )

    doc.add_page_break()

    # ==================================================================
    # CHAPTER 5: RESULTS AND DISCUSSION
    # ==================================================================
    chapter_title(5, "Results and Discussion", "bm_ch5")
    sec_heading("5.1 Outputs", "bm_5_1")

    fig1 = assets_dir / "fig_5_1_routes.png"
    if fig1.exists():
        p_f1 = _add_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=6)
        p_f1.add_run().add_picture(str(fig1), width=Inches(6.1))
        _add_para(doc, "Figure 5.1: Route Optimiser Comparison Output (Majestic to Electronic City)", size=10.5, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    fig2 = assets_dir / "fig_5_2_charts.png"
    if fig2.exists():
        p_f2 = _add_para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=6)
        p_f2.add_run().add_picture(str(fig2), width=Inches(6.1))
        _add_para(doc, "Figure 5.2: Observed Execution Time Across Six Bengaluru BMTC Corridors (100 Trials)", size=10.5, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)

    sec_heading("5.1.1 Dataset Summary", size=12)
    _add_para(
        doc,
        "The extracted Bengaluru BMTC core trunk network consists of 390 canonical stops, 471 undirected weighted road "
        "connections, and 25 preserved BMTC routes forming a single connected component covering Majestic/KBS, Shivajinagar, "
        "KR Market, Silk Board, Electronic City, Koramangala, Indiranagar, Whitefield, Marathahalli, Hebbal, "
        "Banashankari, Jayanagar, Yeshwanthpur, Vijayanagar, Rajajinagar, HSR Layout, Bannerghatta Road, and MG Road."
    )

    sec_heading("5.1.2 Algorithm Evaluation Results", size=12)
    _add_para(
        doc,
        "Table 5.1 summarises observed routes, stop counts, distances, and 100-trial average execution times across "
        "six major Bengaluru corridors:"
    )

    res_tbl = doc.add_table(rows=7, cols=5)
    res_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_cell_borders(res_tbl)
    r_headers = ["Bengaluru Corridor", "BFS (Stops / km)", "BFS Avg (\u00b5s)", "Dijkstra (Stops / km)", "Dijkstra Avg (\u00b5s)"]
    r_data = [
        ["Majestic \u2192 Shivajinagar", "5 / 4.006 km", "42.97 \u00b5s", "7 / 3.642 km", "296.05 \u00b5s"],
        ["Majestic \u2192 Electronic City", "25 / 18.907 km", "308.34 \u00b5s", "28 / 18.069 km", "1418.68 \u00b5s"],
        ["Silk Board \u2192 Koramangala", "5 / 2.299 km", "35.83 \u00b5s", "6 / 1.736 km", "180.16 \u00b5s"],
        ["Indiranagar \u2192 Whitefield", "30 / 16.478 km", "345.57 \u00b5s", "33 / 14.999 km", "1586.28 \u00b5s"],
        ["Hebbal \u2192 Yeshwanthpur", "14 / 8.399 km", "71.74 \u00b5s", "14 / 8.399 km", "294.84 \u00b5s"],
        ["Banashankari \u2192 Jayanagar", "6 / 2.230 km", "32.00 \u00b5s", "6 / 2.230 km", "179.05 \u00b5s"],
    ]
    for j, h in enumerate(r_headers):
        p = res_tbl.rows[0].cells[j].paragraphs[0]
        p.paragraph_format.space_after = Pt(3)
        _set_run_font(p.add_run(h), size_pt=10.5, bold=True)
    for i, row in enumerate(r_data, start=1):
        for j, val in enumerate(row):
            p = res_tbl.rows[i].cells[j].paragraphs[0]
            p.paragraph_format.space_after = Pt(3)
            _set_run_font(p.add_run(val), size_pt=10.5)

    sec_heading("5.2 Performance Analysis", "bm_5_2")
    _add_para(
        doc,
        "Measured timings confirm the theoretical complexity bounds. BFS consistently completes in 32\u2013346 \u00b5s because "
        "each vertex is enqueued once in O(V + E) time using simple O(1) deque operations. Dijkstra executes in "
        "179\u20131586 \u00b5s due to O(log V) binary-heap insertions and distance-map updates during edge relaxation. "
        "Automated verification via pytest passed all 18 unit and Flask integration tests in under 1 second."
    )

    sec_heading("5.3 Comparison and Observations", "bm_5_3")
    _add_para(
        doc,
        "On four of the six tested corridors (Majestic \u2192 Shivajinagar, Majestic \u2192 Electronic City, Silk Board \u2192 "
        "Koramangala, and Indiranagar \u2192 Whitefield), BFS and Dijkstra naturally diverge: BFS takes fewer stops via "
        "longer road segments, whereas Dijkstra saves up to 1.479 km by routing through shorter local consecutive links. "
        "On Hebbal \u2192 Yeshwanthpur and Banashankari \u2192 Jayanagar, the minimum-stop route is also the shortest distance."
    )

    doc.add_page_break()

    # ==================================================================
    # CHAPTER 6: CONCLUSION AND FUTURE SCOPE
    # ==================================================================
    chapter_title(6, "Conclusion and Future Scope", "bm_ch6")
    sec_heading("6.1 Conclusion", "bm_6_1")
    _add_para(
        doc,
        "The City Bus Route Optimiser successfully demonstrates practical graph algorithm engineering by modelling "
        "390 real Bengaluru BMTC bus stops and 471 weighted connections in an O(V + E) Adjacency List. Implementing "
        "BFS and Dijkstra manually in Python clearly proves their distinct optimisation objectives: BFS finds minimum-stop "
        "paths in O(V + E) time, while Dijkstra guarantees minimum-distance paths in O((V + E) log V) time."
    )
    _add_para(
        doc,
        "Combining Flask APIs, real multi-trial benchmarking, dual SVG/Leaflet visualisations, Chart.js analytics, "
        "and a Black & Blue Glassmorphism UI creates an accessible academic tool deployed publicly on GitHub and "
        "GitHub Pages."
    )

    sec_heading("6.2 Future Scope", "bm_6_2")
    for b in [
        "Scale to the complete 10,171-stop, 5,005-route BMTC GTFS network using spatial indexing and server-side pagination.",
        "Incorporate A* Search with Haversine distance heuristics and compare search space expansion against Dijkstra.",
        "Integrate bus transfer wait penalties and GTFS departure timetables for time-dependent routing.",
        "Persist user-added bus stops and connections in SQLite or PostgreSQL.",
    ]:
        _add_bullet(doc, b)

    doc.add_page_break()

    # ==================================================================
    # REFERENCES AND BIBLIOGRAPHY
    # ==================================================================
    heading_center("REFERENCES AND BIBLIOGRAPHY", size=14, space_after=16, bookmark="bm_refs")
    refs = [
        "[1] Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). Introduction to Algorithms (4th ed.). MIT Press.",
        "[2] Sedgewick, R., & Wayne, K. (2011). Algorithms (4th ed.). Addison-Wesley Professional.",
        "[3] Vonter. BMTC GTFS Dataset (bmtc-gtfs, feed v20261204, sourced from Namma BMTC 2.0). https://github.com/Vonter/bmtc-gtfs",
        "[4] Bengaluru Metropolitan Transport Corporation (BMTC). Official Portal. https://mybmtc.karnataka.gov.in/english",
        "[5] Pallets Projects. Flask Web Framework Documentation. https://flask.palletsprojects.com/",
        "[6] Python Software Foundation. collections.deque, heapq, and time.perf_counter Documentation. https://docs.python.org/3/",
        "[7] Chart.js Contributors. Chart.js Documentation. https://www.chartjs.org/",
        "[8] Agafonkin, V. Leaflet.js Interactive Maps & OpenStreetMap Contributors. https://leafletjs.com/",
        "[9] Project GitHub Repository: https://github.com/Akshay7483/City-Bus-Route-Optimiser",
        "[10] Live GitHub Pages Deployment: https://akshay7483.github.io/City-Bus-Route-Optimiser/",
    ]
    for r in refs:
        _add_para(doc, r, size=11.5, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=8, line_spacing=1.35)

    doc.save(output_docx)
    print(f"Saved Word report -> {output_docx}")


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "docs" / "City_Bus_Route_Optimiser_Report.docx"
    build_report(out)
