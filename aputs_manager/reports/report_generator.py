import csv
import os
import tempfile
from datetime import datetime
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

class ReportGenerator:
    def __init__(self):
        self.styles = None
        if REPORTLAB_AVAILABLE:
            self.styles = getSampleStyleSheet()

    def generar_reporte_csv(self, datos, nombre_archivo):
        try:
            if not datos:
                return False, "No hay datos para exportar"

            # Normalize path for portability (handle '/tmp' on Windows)
            out_path = nombre_archivo
            if out_path.startswith('/tmp') and os.name == 'nt':
                # Replace /tmp with the platform tempdir
                tail = out_path[len('/tmp'):].lstrip('/\\')
                out_path = os.path.join(tempfile.gettempdir(), tail)

            out_path = os.path.abspath(out_path)
            dirpath = os.path.dirname(out_path)
            if dirpath and not os.path.exists(dirpath):
                try:
                    os.makedirs(dirpath, exist_ok=True)
                except Exception:
                    # If we cannot create directory, fallback to tempdir
                    out_path = os.path.join(tempfile.gettempdir(), os.path.basename(out_path))

            fieldnames = list(datos[0].keys())
            with open(out_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(datos)

            return True, f"Reporte CSV generado: {nombre_archivo}"

        except Exception as e:
            return False, f"Error al generar CSV: {str(e)}"

    def generar_reporte_pdf(self, titulo, datos, nombre_archivo, usuario_nombre=""):
        if not REPORTLAB_AVAILABLE:
            return False, "ReportLab no está instalado. Use: pip install reportlab"

        try:
            doc = SimpleDocTemplate(nombre_archivo, pagesize=letter)
            story = []

            titulo_style = ParagraphStyle(
                'CustomTitle',
                parent=self.styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#0d6efd'),
                spaceAfter=30,
                alignment=1
            )

            story.append(Paragraph(titulo, titulo_style))
            story.append(Spacer(1, 0.2*inch))

            if usuario_nombre:
                info_style = self.styles['Normal']
                story.append(Paragraph(f"<b>Usuario:</b> {usuario_nombre}", info_style))
                story.append(Paragraph(f"<b>Fecha de generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}", info_style))
                story.append(Spacer(1, 0.3*inch))

            if datos:
                headers = list(datos[0].keys())
                table_data = [headers]

                for row in datos:
                    table_data.append([str(row[key]) for key in headers])

                table = Table(table_data)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6efd')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))

                story.append(table)

            doc.build(story)
            return True, f"Reporte PDF generado: {nombre_archivo}"

        except Exception as e:
            return False, f"Error al generar PDF: {str(e)}"

    def generar_reporte_estadisticas_pdf(self, estadisticas, nombre_archivo, usuario_nombre=""):
        if not REPORTLAB_AVAILABLE:
            return False, "ReportLab no está instalado"

        try:
            doc = SimpleDocTemplate(nombre_archivo, pagesize=letter)
            story = []

            titulo_style = ParagraphStyle(
                'CustomTitle',
                parent=self.styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#0d6efd'),
                spaceAfter=30,
                alignment=1
            )

            story.append(Paragraph("Reporte de Estadísticas APUTS", titulo_style))
            story.append(Spacer(1, 0.2*inch))

            if usuario_nombre:
                story.append(Paragraph(f"<b>Usuario:</b> {usuario_nombre}", self.styles['Normal']))
                story.append(Paragraph(f"<b>Fecha:</b> {datetime.now().strftime('%d/%m/%Y')}", self.styles['Normal']))
                story.append(Spacer(1, 0.3*inch))

            data = [
                ['Estadística', 'Valor'],
                ['APUTS Totales', str(estadisticas.get('total', 0))],
                ['Meta de APUTS', str(estadisticas.get('meta', 96))],
                ['APUTS Faltantes', str(estadisticas.get('faltantes', 0))],
                ['Progreso (%)', f"{estadisticas.get('progreso', 0)}%"],
                ['APUTS esta semana', str(estadisticas.get('semana', 0))],
                ['APUTS este mes', str(estadisticas.get('mes', 0))]
            ]

            table = Table(data, colWidths=[3*inch, 2*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6efd')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            story.append(table)

            if estadisticas.get('por_semestre'):
                story.append(Spacer(1, 0.3*inch))
                story.append(Paragraph("<b>APUTS por Semestre</b>", self.styles['Heading2']))
                story.append(Spacer(1, 0.1*inch))

                semestre_data = [['Semestre', 'APUTS']]
                for semestre, total in estadisticas['por_semestre'].items():
                    semestre_data.append([semestre, str(total)])

                semestre_table = Table(semestre_data, colWidths=[3*inch, 2*inch])
                semestre_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#198754')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))

                story.append(semestre_table)

            doc.build(story)
            return True, f"Reporte generado: {nombre_archivo}"

        except Exception as e:
            return False, f"Error: {str(e)}"
