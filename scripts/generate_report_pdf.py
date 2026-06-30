from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer


SOURCE = Path("docs/Rapport_DevOps_NomEtudiant1_NomEtudiant2.md")
OUTPUT = Path("docs/Rapport_DevOps_NomEtudiant1_NomEtudiant2.pdf")


def paragraph_for(line: str, styles):
    text = line.strip()
    if not text:
        return Spacer(1, 0.28 * cm)
    if text.startswith("# "):
        return Paragraph(text[2:], styles["Title"])
    if text.startswith("## "):
        return Paragraph(text[3:], styles["Heading2"])
    if text.startswith("- "):
        return Paragraph("- " + text[2:], styles["Body"])
    if text.startswith("```"):
        return Spacer(1, 0.1 * cm)
    return Paragraph(text.replace("  ", "<br/>"), styles["Body"])


def build() -> None:
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="Body",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=10.5,
            leading=15,
            spaceAfter=5,
        )
    )
    styles["Title"].fontSize = 20
    styles["Title"].leading = 26
    styles["Heading2"].fontSize = 14
    styles["Heading2"].leading = 18
    styles["Heading2"].spaceBefore = 12
    styles["Heading2"].spaceAfter = 7

    story = []
    in_code = False
    h2_count = 0
    for raw_line in SOURCE.read_text(encoding="utf-8").splitlines():
        line = raw_line.rstrip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            story.append(Paragraph(line.replace(" ", "&nbsp;"), styles["Code"]))
            continue
        if line.startswith("## "):
            h2_count += 1
            if h2_count > 1:
                story.append(PageBreak())
        item = paragraph_for(line, styles)
        story.append(item)
        if line.startswith("## Page de garde"):
            story.append(Spacer(1, 0.5 * cm))

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title="Rapport DevOps - Bibliotheque DevOps",
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(19 * cm, 1 * cm, f"Page {doc.page}")
    canvas.drawString(2 * cm, 1 * cm, "Mini-projet DevOps 2025-2026")
    canvas.restoreState()


if __name__ == "__main__":
    build()
