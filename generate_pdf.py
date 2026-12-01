#!/usr/bin/env python3
"""
Genera un PDF con todas las preguntas del banco `preguntes.json`
organizadas por tema y presentadas en dos columnas.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Sequence
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    Paragraph,
    Spacer,
)


Question = Dict[str, object]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Genera un PDF con todas las preguntas del banco."
    )
    parser.add_argument(
        "--input",
        default="preguntes.json",
        help="Ruta al archivo JSON de preguntas (por defecto %(default)s)",
    )
    parser.add_argument(
        "--output",
        default="preguntes.pdf",
        help="Nombre del PDF de salida (por defecto %(default)s)",
    )
    return parser.parse_args()


def load_questions(path: Path) -> List[Question]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return sorted(
        data,
        key=lambda item: (int(item.get("unit", 0)), str(item.get("id", ""))),
    )


def build_styles() -> Dict[str, ParagraphStyle]:
    base_styles = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle(
            "Title",
            parent=base_styles["Heading1"],
            fontSize=14,
            leading=18,
            spaceAfter=6,
            alignment=1,
        ),
        "unit": ParagraphStyle(
            "Unit",
            parent=base_styles["Heading2"],
            fontSize=11,
            leading=14,
            textColor=colors.HexColor("#2563eb"),
            spaceBefore=6,
            spaceAfter=4,
        ),
        "question": ParagraphStyle(
            "Question",
            parent=base_styles["BodyText"],
            fontSize=9,
            leading=11,
            spaceAfter=2,
        ),
        "options": ParagraphStyle(
            "Options",
            parent=base_styles["BodyText"],
            fontSize=9,
            leading=11,
            leftIndent=8,
            spaceAfter=6,
        ),
    }
    return styles


def question_block(question: Question, styles: Dict[str, ParagraphStyle]) -> Sequence:
    q_id = question.get("id", "????")
    q_text = escape(str(question.get("question", "")).strip())

    paragraphs = [
        Paragraph(f"<b>{q_id}</b> · {q_text}", styles["question"]),
        Paragraph("☐ Verdadero&nbsp;&nbsp;&nbsp;&nbsp;☐ Falso", styles["options"]),
    ]
    paragraphs.append(Spacer(0, 2))
    return paragraphs


def build_story(questions: List[Question], styles: Dict[str, ParagraphStyle]):
    story = [
        Paragraph("Banco de preguntas · Bioquímica", styles["title"]),
        Spacer(0, 6),
    ]

    current_unit = None
    for question in questions:
        unit = question.get("unit")
        if unit != current_unit:
            story.append(Paragraph(f"Tema {unit}", styles["unit"]))
            current_unit = unit
        story.extend(question_block(question, styles))
    return story


def create_doc(output_path: Path) -> BaseDocTemplate:
    page_width, page_height = A4
    margin = 15 * mm
    gutter = 8 * mm
    usable_width = page_width - 2 * margin
    column_width = (usable_width - gutter) / 2

    frames = [
        Frame(margin, margin, column_width, page_height - 2 * margin, id="col1"),
        Frame(
            margin + column_width + gutter,
            margin,
            column_width,
            page_height - 2 * margin,
            id="col2",
        ),
    ]

    doc = BaseDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=margin,
        title="Banco de preguntas · Bioquímica",
        author="Auto generado",
    )
    doc.addPageTemplates([PageTemplate(id="TwoCol", frames=frames)])
    return doc


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        raise SystemExit(f"No se encontró el archivo {input_path}")

    questions = load_questions(input_path)
    styles = build_styles()
    story = build_story(questions, styles)
    doc = create_doc(output_path)
    doc.build(story)
    print(f"PDF creado en: {output_path.resolve()}")


if __name__ == "__main__":
    main()
