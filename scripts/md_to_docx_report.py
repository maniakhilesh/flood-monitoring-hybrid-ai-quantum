from pathlib import Path
from datetime import datetime

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_BREAK
from docx.shared import Pt


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Hybrid_AI_Quantum_Flood_Report.docx-ready.md"
TARGET = ROOT / "Hybrid_AI_Quantum_Flood_Report.docx"

MAJOR_SECTIONS = {
    "## 1. Title Page",
    "## 2. Certificate Page",
    "## 3. Declaration Page",
    "## 4. Acknowledgement",
    "## 5. Abstract (300–400 words)",
    "## 6. Table of Contents",
    "## 7. List of Figures",
    "## 8. List of Tables",
    "## 9. Abbreviations List",
    "## 10. Chapter 1: Introduction",
    "## 11. Chapter 2: Literature Review",
    "## 12. Chapter 3: System Architecture",
    "## 13. Chapter 4: Technologies Used",
    "## 14. Chapter 5: System Design",
    "## 15. Chapter 6: Implementation Details",
    "## 16. Chapter 7: Results and Output Screenshots Description",
    "## 17. Chapter 8: Testing and Validation",
    "## 18. Chapter 9: Advantages of the Proposed System",
    "## 19. Chapter 10: Limitations of the System",
    "## 20. Chapter 11: Future Enhancements",
    "## 21. Chapter 12: Applications",
    "## 22. Chapter 13: Conclusion",
    "## 23. References (IEEE Style)",
    "## 24. Appendix",
}


def apply_base_style(document: Document) -> None:
    style = document.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    paragraph_format = style.paragraph_format
    paragraph_format.line_spacing = 1.5
    paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def add_page_number(paragraph) -> None:
    run = paragraph.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")

    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"

    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")

    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_end)


def configure_sections(document: Document) -> None:
    section = document.sections[0]
    section.different_first_page_header_footer = True
    header_para = section.header.paragraphs[0]
    header_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    add_page_number(header_para)


def add_heading(document: Document, text: str, level: int) -> None:
    heading = document.add_heading(text.strip(), level=level)
    heading.runs[0].font.name = "Times New Roman"
    if level == 1:
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if level == 2 and "Chapter" in text:
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_paragraph(document: Document, text: str) -> None:
    para = document.add_paragraph(text.rstrip())
    para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def add_title_line(document: Document, text: str) -> None:
    para = document.add_paragraph(text)
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if para.runs:
        para.runs[0].font.name = "Times New Roman"
        para.runs[0].font.size = Pt(12)


def convert_markdown_to_docx(source: Path, target: Path) -> None:
    lines = source.read_text(encoding="utf-8").splitlines()
    document = Document()
    apply_base_style(document)
    configure_sections(document)

    on_title_page = False
    title_page_buffer: list[str] = []

    for raw_line in lines:
        line = raw_line.rstrip("\n")

        if not line.strip():
            if on_title_page:
                title_page_buffer.append("")
                continue
            document.add_paragraph("")
            continue

        if line.startswith("## 1. Title Page"):
            on_title_page = True
            title_page_buffer.clear()
            continue

        if on_title_page and line.startswith("---"):
            for tline in title_page_buffer:
                if tline.strip():
                    add_title_line(document, tline.replace("**", ""))
                else:
                    document.add_paragraph("")
            document.add_page_break()
            on_title_page = False
            title_page_buffer.clear()
            continue

        if on_title_page:
            cleaned = line
            if cleaned.startswith("# "):
                cleaned = cleaned[2:]
            title_page_buffer.append(cleaned)
            continue

        if line in MAJOR_SECTIONS and document.paragraphs:
            prev_text = document.paragraphs[-1].text.strip()
            if prev_text:
                document.add_page_break()

        if line.startswith("---"):
            continue

        if line.startswith("### "):
            add_heading(document, line[4:], 3)
            continue

        if line.startswith("## "):
            add_heading(document, line[3:], 2)
            continue

        if line.startswith("# "):
            add_heading(document, line[2:], 1)
            continue

        if line.startswith("```"):
            para = document.add_paragraph(line)
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            if para.runs:
                para.runs[0].font.name = "Courier New"
                para.runs[0].font.size = Pt(10)
            continue

        add_paragraph(document, line)

    try:
        document.save(target)
    except PermissionError:
        stamped = datetime.now().strftime("%Y%m%d_%H%M%S")
        fallback = target.with_name(f"{target.stem}_formatted_{stamped}{target.suffix}")
        document.save(fallback)
        print(f"Primary file locked. Created: {fallback}")
        return


if __name__ == "__main__":
    convert_markdown_to_docx(SOURCE, TARGET)
    print(f"Created: {TARGET}")
