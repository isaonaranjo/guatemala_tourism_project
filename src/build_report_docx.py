"""Build a Word report from the final Markdown report."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK
from docx.shared import Inches, Pt, RGBColor


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_MD = PROJECT_ROOT / "deliverables" / "Final_Project_Report.md"
REPORT_DOCX = PROJECT_ROOT / "deliverables" / "Final_Project_Report_CRISP_DM.docx"


def set_run_font(run, size: int, bold: bool = False, color: str = "111111") -> None:
    run.font.name = "Arial"
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)


def add_manual_contents(document: Document) -> None:
    document.add_heading("Contents", level=1)
    contents = [
        ("1. Business Understanding", "Definition of objectives, requirements, and business context"),
        ("2. Exploratory Analysis and Data Understanding", "Data collected, visualizations, variables, statistics, and quality"),
        ("3. Data Preparation", "Data cleansing, feature selection, and feature engineering"),
        ("4. Modelling", "Task type, algorithms, theory, and hyperparameter adjustment"),
        ("5. Evaluation", "Results evaluation, validation, and interpretation"),
        ("6. Deployment", "Repeatable pipeline and stakeholder use"),
        ("7. Conclusions", "Main findings, recommendations, and limitations"),
    ]
    table = document.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    header = table.rows[0].cells
    header[0].text = "Section"
    header[1].text = "What it covers"
    for section, description in contents:
        row = table.add_row().cells
        row[0].text = section
        row[1].text = description
    document.add_page_break()


def build_docx() -> None:
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)

    styles = document.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(10.5)
    for style_name, size, color in [
        ("Heading 1", 17, "1E6B52"),
        ("Heading 2", 13, "10251F"),
        ("Heading 3", 11, "10251F"),
    ]:
        style = styles[style_name]
        style.font.name = "Arial"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)

    title = document.add_paragraph()
    title_run = title.add_run("Exploring Guatemala as a Tourist Destination Through Data")
    set_run_font(title_run, 24, True, "10251F")

    subtitle = document.add_paragraph()
    subtitle_run = subtitle.add_run("Complete Data Science Project Report")
    set_run_font(subtitle_run, 14, False, "6C6A61")

    meta = document.add_paragraph()
    meta_run = meta.add_run("Team: Hyerim Hong, Isabel Ortiz Naranjo, George, and Arnau Oliva\nCourse: Data Science\nSources: INGUAT 2024-2025 and World Bank WDI")
    set_run_font(meta_run, 10, False, "333333")
    document.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    add_manual_contents(document)

    for raw_line in REPORT_MD.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("# Exploring Guatemala"):
            continue
        if line.startswith("## "):
            document.add_heading(line[3:], level=1)
        elif line.startswith("### "):
            document.add_heading(line[4:], level=2)
        elif line.startswith("- "):
            paragraph = document.add_paragraph(style="List Bullet")
            paragraph.add_run(line[2:])
        elif line.startswith("> "):
            paragraph = document.add_paragraph()
            run = paragraph.add_run(line[2:])
            set_run_font(run, 11, True, "1E6B52")
        else:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.space_after = Pt(5)
            paragraph.add_run(line)

    REPORT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    document.save(REPORT_DOCX)
    print(REPORT_DOCX)


if __name__ == "__main__":
    build_docx()
