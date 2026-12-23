
import matplotlib
import os
import re
import html
from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

SOURCE = ROOT / "reports" / "final_report.md"
OUTPUT = ROOT / "reports" / "final_report.pdf"

if not SOURCE.exists():
    raise FileNotFoundError(f"Report not found: {SOURCE}")


# --------------------------------------------------
# 2. REGISTER UNICODE FONT
# --------------------------------------------------

font_dir = os.path.join(
    matplotlib.get_data_path(),
    "fonts",
    "ttf"
)

regular_font = os.path.join(font_dir, "DejaVuSans.ttf")
bold_font = os.path.join(font_dir, "DejaVuSans-Bold.ttf")
oblique_font = os.path.join(font_dir, "DejaVuSans-Oblique.ttf")
bold_oblique_font = os.path.join(font_dir, "DejaVuSans-BoldOblique.ttf")

for font_path in [
    regular_font,
    bold_font,
    oblique_font,
    bold_oblique_font
]:
    if not os.path.exists(font_path):
        raise FileNotFoundError(
            f"Required font not found: {font_path}"
        )

pdfmetrics.registerFont(
    TTFont("DejaVuSans", regular_font)
)

pdfmetrics.registerFont(
    TTFont("DejaVuSans-Bold", bold_font)
)

pdfmetrics.registerFont(
    TTFont("DejaVuSans-Oblique", oblique_font)
)

pdfmetrics.registerFont(
    TTFont("DejaVuSans-BoldOblique", bold_oblique_font)
)

pdfmetrics.registerFontFamily(
    "DejaVuSans",
    normal="DejaVuSans",
    bold="DejaVuSans-Bold",
    italic="DejaVuSans-Oblique",
    boldItalic="DejaVuSans-BoldOblique"
)


# --------------------------------------------------
# 3. PDF STYLES
# --------------------------------------------------

styles = getSampleStyleSheet()

# Set Unicode font for default styles
for style in styles.byName.values():
    style.fontName = "DejaVuSans"

styles.add(ParagraphStyle(
    name="ReportTitle",
    parent=styles["Title"],
    fontName="DejaVuSans-Bold",
    fontSize=22,
    leading=28,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#17365D"),
    spaceAfter=18
))

styles.add(ParagraphStyle(
    name="SectionHeading",
    parent=styles["Heading1"],
    fontName="DejaVuSans-Bold",
    fontSize=15,
    leading=19,
    textColor=colors.HexColor("#17365D"),
    spaceBefore=14,
    spaceAfter=8
))

styles.add(ParagraphStyle(
    name="SubHeading",
    parent=styles["Heading2"],
    fontName="DejaVuSans-Bold",
    fontSize=12,
    leading=16,
    textColor=colors.HexColor("#2874A6"),
    spaceBefore=10,
    spaceAfter=6
))

styles.add(ParagraphStyle(
    name="ReportBody",
    parent=styles["BodyText"],
    fontName="DejaVuSans",
    fontSize=9,
    leading=13,
    spaceAfter=6
))

styles.add(ParagraphStyle(
    name="ReportCode",
    parent=styles["BodyText"],
    fontName="DejaVuSans",
    fontSize=7.5,
    leading=10,
    backColor=colors.HexColor("#F2F2F2"),
    borderPadding=6,
    spaceBefore=4,
    spaceAfter=8
))


# --------------------------------------------------
# 4. FORMAT INLINE MARKDOWN
# --------------------------------------------------

def format_inline(text):
    text = html.escape(text.strip())

    # Bold text
    text = re.sub(
        r"\*\*(.*?)\*\*",
        r"<b>\1</b>",
        text
    )

    # Italic text
    text = re.sub(
        r"\*(.*?)\*",
        r"<i>\1</i>",
        text
    )

    # Inline code
    text = re.sub(
        r"`(.*?)`",
        r"<font name='DejaVuSans'>\1</font>",
        text
    )

    return text


# --------------------------------------------------
# 5. TABLE FUNCTIONS
# --------------------------------------------------

def is_separator(line):
    cells = [
        c.strip()
        for c in line.strip().strip("|").split("|")
    ]

    return bool(cells) and all(
        re.fullmatch(r":?-{3,}:?", cell)
        for cell in cells
    )


def make_table(rows):

    parsed = []

    for row in rows:

        raw_cells = [
            cell.strip()
            for cell in row.strip().strip("|").split("|")
        ]

        cells = [
            Paragraph(
                format_inline(cell),
                styles["ReportBody"]
            )
            for cell in raw_cells
        ]

        parsed.append(cells)

    table = Table(
        parsed,
        repeatRows=1,
        hAlign="LEFT"
    )

    table.setStyle(TableStyle([

        (
            "BACKGROUND",
            (0, 0),
            (-1, 0),
            colors.HexColor("#DCE6F1")
        ),

        (
            "TEXTCOLOR",
            (0, 0),
            (-1, 0),
            colors.HexColor("#17365D")
        ),

        (
            "FONTNAME",
            (0, 0),
            (-1, -1),
            "DejaVuSans"
        ),

        (
            "GRID",
            (0, 0),
            (-1, -1),
            0.4,
            colors.grey
        ),

        (
            "VALIGN",
            (0, 0),
            (-1, -1),
            "TOP"
        ),

        (
            "LEFTPADDING",
            (0, 0),
            (-1, -1),
            5
        ),

        (
            "RIGHTPADDING",
            (0, 0),
            (-1, -1),
            5
        ),

        (
            "TOPPADDING",
            (0, 0),
            (-1, -1),
            5
        ),

        (
            "BOTTOMPADDING",
            (0, 0),
            (-1, -1),
            5
        )

    ]))

    return table


# --------------------------------------------------
# 6. READ MARKDOWN REPORT
# --------------------------------------------------

lines = SOURCE.read_text(
    encoding="utf-8"
).splitlines()

story = []

paragraph_buffer = []
table_buffer = []
code_buffer = []

in_code = False


def flush_paragraph():

    if paragraph_buffer:

        content = " ".join(paragraph_buffer)

        story.append(
            Paragraph(
                format_inline(content),
                styles["ReportBody"]
            )
        )

        paragraph_buffer.clear()


def flush_table():

    if table_buffer:

        story.append(
            make_table(table_buffer)
        )

        story.append(
            Spacer(1, 8)
        )

        table_buffer.clear()


# --------------------------------------------------
# 7. PROCESS MARKDOWN CONTENT
# --------------------------------------------------

for line in lines:

    stripped = line.strip()

    # Code block start/end
    if stripped.startswith("```"):

        flush_paragraph()
        flush_table()

        if in_code:

            code_text = "<br/>".join(
                html.escape(x)
                for x in code_buffer
            )

            story.append(
                Paragraph(
                    code_text,
                    styles["ReportCode"]
                )
            )

            code_buffer.clear()
            in_code = False

        else:

            in_code = True

        continue

    if in_code:

        code_buffer.append(line)
        continue

    # Empty line
    if not stripped:

        flush_paragraph()
        flush_table()

        continue

    # Markdown table
    if stripped.startswith("|"):

        flush_paragraph()

        if is_separator(stripped):
            continue

        table_buffer.append(stripped)

        continue

    flush_table()

    # Main title
    if stripped.startswith("# "):

        flush_paragraph()

        story.append(
            Paragraph(
                format_inline(stripped[2:]),
                styles["ReportTitle"]
            )
        )

    # Section heading
    elif stripped.startswith("## "):

        flush_paragraph()

        story.append(
            Paragraph(
                format_inline(stripped[3:]),
                styles["SectionHeading"]
            )
        )

    # Subheading
    elif stripped.startswith("### "):

        flush_paragraph()

        story.append(
            Paragraph(
                format_inline(stripped[4:]),
                styles["SubHeading"]
            )
        )

    # Bullet points
    elif stripped.startswith("- ") or stripped.startswith("* "):

        flush_paragraph()

        story.append(
            Paragraph(
                "• " + format_inline(stripped[2:]),
                styles["ReportBody"]
            )
        )

    # Numbered lists
    elif re.match(r"^\d+\.\s", stripped):

        flush_paragraph()

        story.append(
            Paragraph(
                format_inline(stripped),
                styles["ReportBody"]
            )
        )

    # Normal paragraphs
    else:

        paragraph_buffer.append(stripped)


# Flush remaining content
flush_paragraph()
flush_table()


# --------------------------------------------------
# 8. CREATE PDF
# --------------------------------------------------

doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=18 * mm,
    leftMargin=18 * mm,
    topMargin=18 * mm,
    bottomMargin=18 * mm,
    title="Zippto Night Owl Analytics Report",
    author="Zippto Night Owl Analytics"
)

doc.build(story)


# --------------------------------------------------
# 9. SUCCESS MESSAGE
# --------------------------------------------------

print("\nPDF created successfully!")
print("Location:", OUTPUT)
print(
    "File size:",
    round(OUTPUT.stat().st_size / 1024, 2),
    "KB"
)
