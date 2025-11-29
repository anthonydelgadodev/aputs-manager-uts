import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from utils.theme import Theme
from reports.report_generator import ReportGenerator
from datetime import datetime
import os

class EstadisticasView:
    def __init__(self, parent, auth_controller, aput_controller, app=None):
        self.parent = parent
        self.auth_controller = auth_controller
        self.aput_controller = aput_controller
        self.app = app
        self.theme = Theme.get_theme('light')
        self.usuario = auth_controller.get_current_user()
        self.report_gen = ReportGenerator()

        self.main_frame = tk.Frame(parent, bg=self.theme['bg_primary'])
        self.main_frame.pack(fill='both', expand=True)

        self.create_header()
        self.create_stats_cards()
        self.create_charts_section()
        self.create_export_section()

        self.load_estadisticas()

    def create_header(self):
        header = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        header.pack(fill='x', padx=20, pady=20)

        tk.Label(
            header,
            text="Mis Estadísticas y Reportes",
            font=('Arial', 20, 'bold'),
            bg=self.theme['bg_primary'],
            fg=self.theme['text_primary']
        ).pack(side='left')

    def create_stats_cards(self):
        container = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        container.pack(fill='x', padx=20, pady=10)

        self.stats_labels = {}

        stats_config = [
            ('total', 'Total APUTS', self.theme['accent'], 0, 0),
            ('meta', 'Meta APUTS', '#6f42c1', 0, 1),
            ('faltantes', 'Faltantes', self.theme['warning'], 0, 2),
            ('progreso', 'Progreso', self.theme['success'], 0, 3),
            ('semana', 'Esta Semana', '#fd7e14', 1, 0),
            ('mes', 'Este Mes', '#20c997', 1, 1)
        ]

        for key, label, color, row, col in stats_config:
            card = tk.Frame(container, bg=color, relief='raised', bd=2)
            card.grid(row=row, column=col, padx=8, pady=8, sticky='nsew')

            value_label = tk.Label(
                card,
                text="0",
                font=('Arial', 28, 'bold'),
                bg=color,
                fg='white'
            )
            value_label.pack(pady=(15, 5))

            tk.Label(
                card,
                text=label,
                font=('Arial', 11),
                bg=color,
                fg='white'
            ).pack(pady=(0, 15))

            self.stats_labels[key] = value_label

        for i in range(4):
            container.columnconfigure(i, weight=1)

    def create_charts_section(self):
        charts_frame = tk.LabelFrame(
            self.main_frame,
            text="Progreso por Semestre",
            font=('Arial', 12, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary'],
            relief='raised',
            bd=2
        )
        charts_frame.pack(fill='both', expand=True, padx=20, pady=10)

        canvas_frame = tk.Frame(charts_frame, bg=self.theme['card_bg'])
        canvas_frame.pack(padx=20, pady=20, fill='both', expand=True)

        self.chart_canvas = tk.Canvas(
            canvas_frame,
            bg='white',
            height=300,
            highlightthickness=1,
            highlightbackground=self.theme['border']
        )
        self.chart_canvas.pack(fill='both', expand=True)

    def create_export_section(self):
        export_frame = tk.LabelFrame(
            self.main_frame,
            text="Exportar Reportes",
            font=('Arial', 12, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary']
        )
        export_frame.pack(fill='x', padx=20, pady=10)

        inner = tk.Frame(export_frame, bg=self.theme['card_bg'])
        inner.pack(padx=20, pady=15)

        buttons_config = [
            ("Exportar PDF - Estadísticas", self.theme['danger'], self.exportar_pdf_stats),
            ("Exportar PDF - APUTS", self.theme['danger'], self.exportar_pdf_aputs),
            ("Exportar CSV", self.theme['success'], self.exportar_csv)
        ]

        for idx, (text, color, command) in enumerate(buttons_config):
            tk.Button(
                inner,
                text=text,
                font=('Arial', 11, 'bold'),
                bg=color,
                fg='white',
                cursor='hand2',
                relief='flat',
                command=command
            ).grid(row=0, column=idx, padx=10, ipadx=20, ipady=10)

    def load_estadisticas(self):
        stats = self.aput_controller.obtener_estadisticas(self.usuario.id)

        if stats:
            self.stats_labels['total'].config(text=str(stats['total']))
            self.stats_labels['meta'].config(text=str(stats['meta']))
            self.stats_labels['faltantes'].config(text=str(stats['faltantes']))
            self.stats_labels['progreso'].config(text=f"{stats['progreso']}%")
            self.stats_labels['semana'].config(text=str(stats['semana']))
            self.stats_labels['mes'].config(text=str(stats['mes']))

            self.draw_progress_bar(stats['progreso'])
            self.draw_semestre_chart(stats.get('por_semestre', {}))

    def draw_progress_bar(self, progreso):
        width = 400
        height = 40
        x_start = 50
        y_start = 20

        self.chart_canvas.delete("progress")

        self.chart_canvas.create_rectangle(
            x_start, y_start, x_start + width, y_start + height,
            fill='#e9ecef',
            outline=self.theme['border'],
            tags="progress"
        )

        progress_width = int((progreso / 100) * width)
        color = self.theme['success'] if progreso >= 75 else self.theme['warning'] if progreso >= 50 else self.theme['danger']

        self.chart_canvas.create_rectangle(
            x_start, y_start, x_start + progress_width, y_start + height,
            fill=color,
            outline='',
            tags="progress"
        )

        self.chart_canvas.create_text(
            x_start + width / 2, y_start + height / 2,
            text=f"Progreso General: {progreso}%",
            font=('Arial', 12, 'bold'),
            fill='white' if progreso > 30 else self.theme['text_primary'],
            tags="progress"
        )

    def draw_semestre_chart(self, por_semestre):
        if not por_semestre:
            return

        x_start = 50
        y_start = 100
        bar_width = 80
        spacing = 30
        max_height = 150

        self.chart_canvas.delete("bars")

        max_value = max(por_semestre.values()) if por_semestre else 1

        for idx, (semestre, cantidad) in enumerate(por_semestre.items()):
            x = x_start + idx * (bar_width + spacing)
            bar_height = int((cantidad / max_value) * max_height)
            y = y_start + max_height - bar_height

            colors_palette = [self.theme['accent'], self.theme['success'], '#6f42c1', '#fd7e14']
            color = colors_palette[idx % len(colors_palette)]

            self.chart_canvas.create_rectangle(
                x, y, x + bar_width, y_start + max_height,
                fill=color,
                outline='',
                tags="bars"
            )

            self.chart_canvas.create_text(
                x + bar_width / 2, y - 15,
                text=str(cantidad),
                font=('Arial', 11, 'bold'),
                fill=self.theme['text_primary'],
                tags="bars"
            )

            self.chart_canvas.create_text(
                x + bar_width / 2, y_start + max_height + 20,
                text=semestre,
                font=('Arial', 10),
                fill=self.theme['text_primary'],
                tags="bars"
            )

    def exportar_pdf_stats(self):
        try:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            filename = filedialog.asksaveasfilename(
                initialdir=desktop,
                title="Guardar Reporte de Estadísticas",
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile=f"estadisticas_aputs_{datetime.now().strftime('%Y%m%d')}.pdf"
            )

            if filename:
                stats = self.aput_controller.obtener_estadisticas(self.usuario.id)
                success, msg = self.report_gen.generar_reporte_estadisticas_pdf(
                    stats,
                    filename,
                    self.usuario.get_nombre_completo()
                )

                if success:
                    messagebox.showinfo("Éxito", msg)
                else:
                    messagebox.showerror("Error", msg)

        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {str(e)}")

    def exportar_pdf_aputs(self):
        try:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            filename = filedialog.asksaveasfilename(
                initialdir=desktop,
                title="Guardar Reporte de APUTS",
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile=f"aputs_{datetime.now().strftime('%Y%m%d')}.pdf"
            )

            if filename:
                aputs = self.aput_controller.obtener_aputs_usuario(self.usuario.id)

                datos_export = []
                for aput in aputs:
                    datos_export.append({
                        'Fecha': aput['fecha'],
                        'Lugar': aput.get('lugar_nombre', 'N/A'),
                        'Cantidad': aput['cantidad'],
                        'Semestre': aput.get('semestre', ''),
                        'Observaciones': aput.get('observaciones', '')
                    })

                success, msg = self.report_gen.generar_reporte_pdf(
                    "Reporte de APUTS",
                    datos_export,
                    filename,
                    self.usuario.get_nombre_completo()
                )

                if success:
                    messagebox.showinfo("Éxito", msg)
                else:
                    messagebox.showerror("Error", msg)

        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {str(e)}")

    def exportar_csv(self):
        try:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            filename = filedialog.asksaveasfilename(
                initialdir=desktop,
                title="Guardar CSV",
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                initialfile=f"aputs_{datetime.now().strftime('%Y%m%d')}.csv"
            )

            if filename:
                aputs = self.aput_controller.obtener_aputs_usuario(self.usuario.id)

                datos_export = []
                for aput in aputs:
                    datos_export.append({
                        'Fecha': aput['fecha'],
                        'Lugar': aput.get('lugar_nombre', 'N/A'),
                        'Tipo': aput.get('lugar_tipo', 'N/A'),
                        'Cantidad': aput['cantidad'],
                        'Semestre': aput.get('semestre', ''),
                        'Observaciones': aput.get('observaciones', '')
                    })

                success, msg = self.report_gen.generar_reporte_csv(datos_export, filename)

                if success:
                    messagebox.showinfo("Éxito", msg)
                else:
                    messagebox.showerror("Error", msg)

        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {str(e)}")

    def refresh(self):
        self.load_estadisticas()

    def destroy(self):
        try:
            if hasattr(self, 'main_frame') and self.main_frame:
                self.main_frame.destroy()
        except Exception:
            pass
