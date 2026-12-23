"""Builds deck/boat-warranty-voice-agent.pptx.

Test results and latency are read from tests/summary.json (written by scripts/summarise_tests.py).
Usage: python scripts/make_deck.py [recording_url]
"""
import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
SUMMARY = json.loads((ROOT / "tests" / "summary.json").read_text(encoding="utf-8"))
RECORDING = sys.argv[1] if len(sys.argv) > 1 else "https://drive.google.com/file/d/1Z5kLSjJaLcvnWUobSByq4IAbGcNS8hLc/view?usp=sharing"

# Palette and type follow the public boAt (black, red, Metropolis) and Bolna (blue, spectrum, Anek Latin) sites.
# Metropolis is not available in PowerPoint or Google Slides, so headings use Montserrat, its closest match.
INK = RGBColor(0x11, 0x11, 0x11)
MUTED = RGBColor(0x5B, 0x5C, 0x5C)
ACCENT = RGBColor(0x00, 0x65, 0xDF)
RED = RGBColor(0xDE, 0x2A, 0x2A)
SOFT = RGBColor(0xF4, 0xF5, 0xF7)
LINE = RGBColor(0xD6, 0xD8, 0xDC)
WARN = RGBColor(0xFD, 0xEC, 0xEC)
PALE = RGBColor(0xC9, 0xC9, 0xC9)
GOOD = RGBColor(0x17, 0x6B, 0x3A)
BAD = RGBColor(0xB0, 0x2A, 0x2A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SPECTRUM = ["F0699B", "FE7477", "FF8F36", "FECB4A", "67CB4C", "4078D9", "4A45C9"]
HEAD, BODY, MONO = "Montserrat", "Anek Latin", "Space Mono"

DEMO = "https://boat-warranty-agent.vercel.app"
UNITS = ("https://www.businesstoday.in/amp/markets/ipo-corner/story/boat-parent-imagine-marketing-files-"
         "updated-drhp-for-rs-1500-crore-ipo-check-details-500014-2025-10-29")
WAGES = "https://myoperator.com/blog/ai-support-agent-vs-call-center-india-cost-2026"
FX = "https://tradingeconomics.com/india/currency"

deck = Presentation()
deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)


def text(slide, left, top, width, height, lines, size=18, color=INK, bold=False, align=PP_ALIGN.LEFT):
    """lines: strings, or (string, options) with options size, color, bold, link."""
    frame = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height)).text_frame
    frame.word_wrap = True
    for index, line in enumerate(lines):
        line, options = line if isinstance(line, tuple) else (line, {})
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_after = Pt(options.get("after", 8))
        run = paragraph.add_run()
        run.text = line
        run.font.size = Pt(options.get("size", size))
        run.font.name = options.get("font", BODY)
        run.font.bold = options.get("bold", bold)
        run.font.color.rgb = options.get("color", color)
        if options.get("link"):
            run.hyperlink.address = options["link"]
    return frame


def spectrum(slide, top, height):
    """A thin gradient strip in Bolna's spectrum colours."""
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(top), deck.slide_width, Inches(height))
    shape.line.fill.background()
    shape.fill.gradient()
    shape.fill.gradient_angle = 0
    stops = shape.fill._xPr.find(qn("a:gradFill")).find(qn("a:gsLst"))
    for stop in list(stops):
        stops.remove(stop)
    for index, colour in enumerate(SPECTRUM):
        stop = stops.makeelement(qn("a:gs"), {"pos": str(round(index * 100000 / (len(SPECTRUM) - 1)))})
        stop.append(stop.makeelement(qn("a:srgbClr"), {"val": colour}))
        stops.append(stop)


def dot(slide, left, top, size):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(left), Inches(top), Inches(size), Inches(size))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RED
    shape.line.fill.background()


def slide_with_title(title, subtitle="", dark=False):
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    if dark:
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = INK
    spectrum(slide, 7.41, 0.09)
    if title:
        dot(slide, 0.34, 0.62, 0.16)
        text(slide, 0.6, 0.35, 12.2, 0.8, [(title, {"font": HEAD})], size=30, bold=True)
    if subtitle:
        text(slide, 0.6, 1.1, 12.2, 0.5, [subtitle], size=17, color=MUTED)
    text(slide, 0.6, 6.98, 8, 0.35, ["Mock data. Not affiliated with boAt."], size=11, color=PALE if dark else MUTED)
    text(slide, 11.7, 6.98, 1.2, 0.35, [str(len(deck.slides))], size=11, color=PALE if dark else MUTED,
         align=PP_ALIGN.RIGHT)
    return slide


def box(slide, left, top, width, height, label, fill=SOFT, size=13, color=INK, bold=False, font=BODY, edge=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top),
                                   Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.adjustments[0] = 0.12
    if edge is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = edge
        shape.line.width = Pt(1.25)
    frame = shape.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    frame.margin_left = frame.margin_right = Inches(0.06)
    for index, line in enumerate(label.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = PP_ALIGN.CENTER
        run = paragraph.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = font
    return shape


def arrow(slide, x1, y1, x2, y2):
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    line.line.color.rgb = MUTED
    line.line.width = Pt(1.5)
    tail = line.line._get_or_add_ln().makeelement(qn("a:tailEnd"), {"type": "triangle"})
    line.line._get_or_add_ln().append(tail)


def table(slide, left, top, widths, rows, size=13, row_height=0.34):
    grid = slide.shapes.add_table(len(rows), len(widths), Inches(left), Inches(top),
                                  Inches(sum(widths)), Inches(row_height * len(rows))).table
    for column, width in enumerate(widths):
        grid.columns[column].width = Inches(width)
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = grid.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = INK if r == 0 else (SOFT if r % 2 else WHITE)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            paragraph = cell.text_frame.paragraphs[0]
            run = paragraph.add_run()
            run.text = value
            run.font.name = HEAD if r == 0 else BODY
            run.font.size = Pt(size)
            run.font.bold = r == 0 or value in ("Pass", "Fail")
            run.font.color.rgb = WHITE if r == 0 else GOOD if value == "Pass" else BAD if value == "Fail" else INK


# 1 Title
slide = slide_with_title("", dark=True)
dot(slide, 0.95, 1.05, 0.2)
text(slide, 1.25, 0.93, 8, 0.45, [("Warranty support line", {"font": HEAD})], size=16, color=WHITE, bold=True)
text(slide, 0.9, 1.9, 11.5, 2.2, [("A voice agent that books", {"font": HEAD, "after": 0, "color": WHITE}),
                                  ("boAt warranty replacements", {"font": HEAD, "color": RED})], size=44, bold=True)
text(slide, 0.9, 4.25, 11.5, 2, [
    ("boAt  |  Inbound warranty replacement and order support  |  English and Hindi", {"color": WHITE}),
    ("Deepak Jain  |  PGP Cohort IV, Batch 2027", {"color": WHITE}),
    ("Mesa School of Business, 23 December 2026  |  Voice by Bolna", {"color": PALE}),
], size=20)

# 2 Problem
slide = slide_with_title("The problem", "A faulty product means a phone call, a queue and a manual warranty lookup")
table(slide, 0.6, 1.9, [4.4, 3.0, 4.7], [
    ["What", "Number", "Basis"],
    ["boAt units sold in India, FY25", "Over 34 million", "Business Today, citing the updated DRHP"],
    ["Warranty calls a month", "About 57,000", "Estimate: 2% of units a year, divided by 12"],
    ["Human cost per call today", "About \u20b980", "Estimate: \u20b9500 to \u20b91,175 an hour, 10 calls an hour"],
    ["Cost of these calls a month", "About \u20b946 lakh", "Estimate: 57,000 x \u20b980"],
], size=15, row_height=0.55)
text(slide, 0.6, 5.0, 12, 1.4, [
    "Callers want one of two things: a replacement pickup, or to know where an order is.",
    "boAt's call volume is not public. The 2% call rate is our assumption and the pilot measures it.",
], size=18)
text(slide, 0.6, 6.3, 12, 0.6, [("Source: units sold (Business Today)", {"link": UNITS, "color": ACCENT}),
                                 ("Source: call-centre hourly rate (MyOperator, a vendor)",
                                  {"link": WAGES, "color": ACCENT})], size=11)

# 3 Why voice
slide = slide_with_title("Why voice AI, why now", "The whole job is rules plus lookups, and callers already phone in")
table(slide, 0.6, 1.9, [3.6, 8.5], [
    ["The human step today", "What the agent does instead"],
    ["Ask who is calling", "Checks mobile number and delivery pincode before sharing anything"],
    ["Look up the order and warranty", "Reads them from the order system during the call"],
    ["Decide if it qualifies", "Uses the system's answer, never its own guess"],
    ["Arrange a pickup", "Offers real slots, reads them back, books only after a clear yes"],
    ["Escalate the hard cases", "Raises a ticket and reads the number and callback time"],
], size=15, row_height=0.5)
text(slide, 0.6, 5.4, 12, 1.2, [
    "Why now: Indian-language speech models and small, fast language models make a Hindi and English "
    "call practical at a few rupees a minute.",
], size=18)

# 4 Demo
slide = slide_with_title("Live demo", "Open the page, allow the microphone, press the call button")
text(slide, 0.6, 1.9, 12, 1.6, [
    (DEMO.replace("https://", ""), {"size": 30, "bold": True, "font": HEAD, "color": ACCENT, "link": DEMO}),
    ("60-second recording: " + ("watch on Google Drive" if RECORDING else "to be added"),
     {"size": 20, "link": RECORDING} if RECORDING else {"size": 20, "color": BAD}),
])
table(slide, 0.6, 3.6, [3.0, 2.0, 7.1], [
    ["Say this number", "Pincode", "What happens"],
    ["92000 00301", "560102", "Airdopes, no sound: books a pickup"],
    ["92000 00303", "110017", "Where is my smartwatch: order status"],
    ["92000 00304", "500081", "Replacement already open: reads it, books nothing"],
    ["92000 00305", "799001", "No pickup at this pincode: offers a ticket"],
], size=15, row_height=0.45)

# 5 Call flow
slide = slide_with_title("Call flow", "One happy path, three edge cases")
steps = ["Language, number\n+ pincode", "Product and\nproblem", "Warranty\ncheck", "Pickup\nslots",
         "Read back:\n\"Shall I book it?\"", "Book: read\nRPL number"]
for i, label in enumerate(steps):
    left = 0.6 + i * 2.08
    last = i == len(steps) - 1
    box(slide, left, 2.0, 1.75, 0.95, label, size=14, bold=True, fill=RED if last else SOFT,
        color=WHITE if last else INK)
    if i:
        arrow(slide, left - 0.33, 2.47, left, 2.47)
edges = [
    (0.6, "Wrong pincode twice", "Shares nothing"),
    (4.76, "Expired or damage not covered", "Says why, books nothing"),
    (8.92, "No clear yes", "\"Yes or no?\" then ends"),
]
for left, when, then in edges:
    x = left + 0.875
    arrow(slide, x, 2.95, x, 3.9)
    box(slide, left, 3.9, 3.3, 0.85, when + "\n" + then, fill=WARN, size=14, edge=RED)
box(slide, 0.6, 5.35, 12.15, 0.75,
    "Ticket with number and callback time: damaged on arrival, wrong item, refund, angry, asks for a person",
    size=15, bold=True, fill=INK, color=WHITE)
arrow(slide, 1.475, 4.75, 1.475, 5.35)
arrow(slide, 5.635, 4.75, 5.635, 5.35)

# 6 Under the hood
slide = slide_with_title("Under the hood", "Bolna runs the call; the order system stays the source of truth")
chain = [("Caller\nweb call widget", 0.6), ("Speech to text\nSoniox v6", 3.7),
         ("LLM + rules\nOpenAI GPT-4.1", 6.8), ("Voice\nSarvam bulbul v3", 9.9)]
for i, (label, left) in enumerate(chain):
    box(slide, left, 2.0, 2.6, 1.0, label, size=16, bold=True)
    if i:
        arrow(slide, left - 0.5, 2.5, left, 2.5)
arrow(slide, 8.1, 3.0, 8.1, 3.8)
box(slide, 0.6, 3.8, 11.9, 0.55, "Six tools calling the order system API", size=15, bold=True, fill=INK, color=WHITE)
tools = ["verify_customer", "get_order_status", "check_warranty", "get_pickup_slots", "book_replacement",
         "raise_ticket"]
for i, name in enumerate(tools):
    box(slide, 0.6 + i * 2.0, 4.55, 1.9, 0.6, name, fill=WHITE, size=11, font=MONO, edge=LINE)
text(slide, 0.6, 5.55, 12, 1.3, [
    "Handoff: a ticket and a callback. There is no live transfer in this version.",
    "Riya first asks \"English or Hindi?\" and changes language only if the caller asks.",
], size=17)

# 7 Proof
slide = slide_with_title("Proof", SUMMARY["headline"])
table(slide, 0.6, 1.7, [0.5, 5.3, 0.9], [["#", "Test", "Result"]] + SUMMARY["tests"], size=12, row_height=0.335)
text(slide, 7.7, 1.7, 5.1, 5.0, [
    ("Voice reply time (3 web calls)", {"bold": True}),
    (f"Median {SUMMARY['voice_median_ms'] / 1000:.1f} s, worst {SUMMARY['voice_worst_ms'] / 1000:.1f} s over "
     f"{SUMMARY['voice_turns']} replies", {"after": 2}),
    ("Component estimate: leaves out the pause before replying and tool calls", {"size": 12, "color": MUTED,
                                                                                "after": 16}),
    ("What failed first, then got fixed", {"bold": True}),
    ("Offered to book before fetching slots", {}),
    ("Asked which product after being told", {}),
    ("Demanded a pincode before raising a ticket", {}),
    ("Did not retry after a server error", {}),
    ("Misheard numbers on web calls: new speech to text", {}),
], size=15)

# 8 Business case
slide = slide_with_title("Business case", "All money figures are estimates until the pilot measures them")
table(slide, 0.6, 1.8, [4.6, 2.6, 4.9], [
    ["Per month", "Amount", "Working"],
    ["Cost per call: human", "About \u20b980", "Hourly rate divided by 10 calls"],
    ["Cost per call: agent, 3 minutes", "About \u20b923", "Measured $0.081 a minute, \u20b992.5 a dollar"],
    ["Today: 57,000 human calls", "\u20b945.6 lakh", "57,000 x \u20b980"],
    ["Agent takes every call", "\u20b913.1 lakh", "57,000 x \u20b923"],
    ["People still handle 30%", "\u20b913.7 lakh", "17,100 x \u20b980"],
    ["Monthly saving", "About \u20b919 lakh", "45.6 minus 13.1 minus 13.7"],
    ["Setup cost", "About \u20b93 lakh", "Estimate: integration and testing"],
    ["Payback", "Under 1 month", "\u20b93 lakh / \u20b919 lakh"],
], size=14, row_height=0.45)
text(slide, 0.6, 6.15, 12, 0.7, [
    ("Agent rate measured on 3 web calls ($0.51 for 6.2 minutes). The 3-minute call length is an assumption.", {}),
    ("Sources: hourly rate (MyOperator); exchange rate (Trading Economics, 22 December 2026)",
     {"link": FX, "color": ACCENT, "size": 11}),
], size=14)

# 9 Risks
slide = slide_with_title("Risks and guardrails", "The three failures that would hurt most")
table(slide, 0.6, 1.9, [3.3, 6.2, 2.6], [
    ["Risk", "Prevention", "Shown by"],
    ["It books without consent", "Reads back product, issue, date and time, then needs a clear yes", "Test 10"],
    ["It leaks order details", "Mobile number and pincode must match; two tries, then nothing shared", "Test 2"],
    ["It invents, or a system fails", "Facts only from the system; one retry, then a ticket", "Tests 3, 12, 13"],
], size=16, row_height=0.75)
text(slide, 0.6, 5.3, 12, 1.3, [
    "Still open: only a few web calls so far; accents, noisy lines and interruptions need more testing.",
    "No live transfer: an angry caller waits for a callback instead of reaching a person at once.",
], size=17)

# 10 Pilot
slide = slide_with_title("Pilot and ask", "4 weeks on warranty calls only")
box(slide, 0.6, 1.9, 12.1, 1.3,
    "Go if at least 70% of eligible calls end in a booking without a human (estimate), "
    "with zero wrong bookings.\nNo-go if even one booking is made without a clear yes.", size=20, bold=True, fill=INK, color=WHITE)
table(slide, 0.6, 3.5, [1.6, 10.5], [
    ["Week", "What happens"],
    ["1", "Connect the real order system, re-run all 13 tests by voice"],
    ["2", "Take a small share of warranty calls; review every booking"],
    ["3 to 4", "Raise the share; measure resolution, reply time and cost per call"],
], size=15, row_height=0.45)
text(slide, 0.6, 5.6, 12, 1.2, [
    ("The ask", {"bold": True, "color": RED, "font": HEAD}),
    "API access to orders and warranty, one support lead for reviews, and a phone line with live transfer.",
], size=18)

target = ROOT / "deck" / "boat-warranty-voice-agent.pptx"
target.parent.mkdir(exist_ok=True)
deck.save(target)
print(f"{len(deck.slides)} slides -> {target.relative_to(ROOT)}")
