"""
Generación de PDF para exportar empresas.
Sin dependencias de UI (tkinter).
"""

from typing import List
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
)
from reportlab.lib.units import inch


def _tabla_header(titulo: str, styles) -> Table:
    tabla = Table([[Paragraph(f"<b>{titulo}</b>", styles["Heading2"])]], colWidths=[7 * inch])
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#D9E2F3")),
        ("ALIGN",      (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
        ("BOX",        (0, 0), (-1, -1), 1, colors.black),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return tabla


def exportar_empresas_pdf(empresas: List[dict], ruta_pdf: str) -> None:
    """
    Genera un PDF con los datos de las empresas indicadas.
    
    Args:
        empresas: lista de dicts con datos de empresa.
        ruta_pdf: ruta de destino del archivo PDF.
    
    Raises:
        Exception: si falla la generación del PDF (propaga al llamador).
    """
    doc = SimpleDocTemplate(
        ruta_pdf,
        pagesize=letter,
        rightMargin=40, leftMargin=40,
        topMargin=40, bottomMargin=40,
    )
    styles = getSampleStyleSheet()
    elementos = []

    for idx, empresa in enumerate(empresas, 1):
        # ── Encabezado datos empresa ──────────────────────────────────────
        elementos.append(_tabla_header("DATOS DE LA EMPRESA", styles))

        datos_empresa = [
            ["Razón Social",    empresa.get("empresa", "")],
            ["CUIT",            empresa.get("cuit", "")],
            ["Contrato",        empresa.get("contrato", "")],
            ["Domicilio",       empresa.get("domicilio", "")],
            ["Localidad",       empresa.get("localidad", "")],
            ["Provincia",       empresa.get("provincia", "")],
            ["Teléfono",        empresa.get("telefono", "")],
            ["Email",           empresa.get("email", "")],
            ["Total Empleados", str(empresa.get("total_empleados", "N/A"))],
        ]

        tabla_datos = Table(datos_empresa, colWidths=[1.5 * inch, 5.5 * inch])
        tabla_datos.setStyle(TableStyle([
            ("GRID",          (0, 0), (-1, -1), 0.5, colors.black),
            ("FONTNAME",      (0, 0), (0, -1),  "Helvetica-Bold"),
            ("FONTSIZE",      (0, 0), (-1, -1), 9),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING",   (0, 0), (-1, -1), 8),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 8),
            ("TOPPADDING",    (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("BACKGROUND",    (0, 0),  (0, -1), colors.HexColor("#F2F2F2")),
            ("BACKGROUND",    (0, -1), (-1, -1), colors.HexColor("#E8F4F8")),
        ]))
        elementos.append(tabla_datos)
        elementos.append(Spacer(1, 0.3 * inch))

        # ── Encabezado exámenes ───────────────────────────────────────────
        elementos.append(_tabla_header("RESUMEN DE EXÁMENES", styles))

        exams_summary = empresa.get("examenes", [])
        examenes_data = [
            [
                Paragraph("<b>Cantidad</b>",     styles["Normal"]),
                Paragraph("<b>Tipo de Examen</b>", styles["Normal"]),
            ]
        ]

        exam_style = [
            ("GRID",          (0, 0), (-1, -1), 0.5, colors.black),
            ("FONTSIZE",      (0, 0), (-1, -1), 9),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING",   (0, 0), (-1, -1), 8),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 8),
            ("TOPPADDING",    (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("BACKGROUND",    (0, 0), (-1, 0),  colors.HexColor("#F2F2F2")),
            ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
            ("ALIGN",         (0, 0), (0, -1),  "CENTER"),
        ]

        if exams_summary:
            total_examenes = 0
            for count, exam_type in exams_summary:
                examenes_data.append([str(count), exam_type])
                total_examenes += count
            examenes_data.append([
                Paragraph("<b>TOTAL ESTUDIOS</b>", styles["Normal"]),
                Paragraph(f"<b>{total_examenes}</b>", styles["Normal"]),
            ])
            exam_style.append(("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#FFF2CC")))
            exam_style.append(("FONTNAME",   (0, -1), (-1, -1), "Helvetica-Bold"))
        else:
            examenes_data.append(["N/A", "No hay datos de exámenes cargados"])

        tabla_examenes = Table(examenes_data, colWidths=[1.5 * inch, 5.5 * inch])
        tabla_examenes.setStyle(TableStyle(exam_style))
        elementos.append(tabla_examenes)

        if idx < len(empresas):
            elementos.append(PageBreak())

    doc.build(elementos)
