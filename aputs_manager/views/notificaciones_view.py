import tkinter as tk
from tkinter import ttk, messagebox
from utils.theme import Theme

class NotificacionesView:
    def __init__(self, parent, auth_controller, db, app=None):
        self.parent = parent
        self.auth_controller = auth_controller
        self.db = db
        self.app = app
        self.theme = Theme.get_theme('light')
        self.usuario = auth_controller.get_current_user()

        self.main_frame = tk.Frame(parent, bg=self.theme['bg_primary'])
        self.main_frame.pack(fill='both', expand=True)

        self.create_header()
        self.create_notifications_list()

        self.load_notificaciones()

    def create_header(self):
        header = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        header.pack(fill='x', padx=20, pady=20)

        tk.Label(
            header,
            text="Notificaciones",
            font=('Arial', 20, 'bold'),
            bg=self.theme['bg_primary'],
            fg=self.theme['text_primary']
        ).pack(side='left')

        buttons_frame = tk.Frame(header, bg=self.theme['bg_primary'])
        buttons_frame.pack(side='right')

        tk.Button(
            buttons_frame,
            text="Marcar todas como leídas",
            font=('Arial', 10, 'bold'),
            bg=self.theme['success'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.marcar_todas_leidas
        ).pack(side='left', padx=5, ipadx=10, ipady=6)

        tk.Button(
            buttons_frame,
            text="Limpiar todas",
            font=('Arial', 10, 'bold'),
            bg=self.theme['danger'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.limpiar_todas
        ).pack(side='left', padx=5, ipadx=10, ipady=6)

    def create_notifications_list(self):
        container = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        container.pack(fill='both', expand=True, padx=20, pady=10)

        canvas = tk.Canvas(container, bg=self.theme['bg_primary'], highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg=self.theme['bg_primary'])

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.notif_container = self.scrollable_frame

    def load_notificaciones(self):
        for widget in self.notif_container.winfo_children():
            widget.destroy()

        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute('''
                SELECT id, mensaje, tipo, leida, fecha
                FROM notificaciones
                WHERE usuario_id = ?
                ORDER BY fecha DESC
            ''', (self.usuario.id,))

            rows = cursor.fetchall()
            self.db.close()

            if not rows:
                tk.Label(
                    self.notif_container,
                    text="No tienes notificaciones",
                    font=('Arial', 14),
                    bg=self.theme['bg_primary'],
                    fg=self.theme['text_secondary']
                ).pack(pady=50)
                return

            for row in rows:
                self.create_notification_card(
                    row['id'],
                    row['mensaje'],
                    row['tipo'],
                    row['leida'],
                    row['fecha']
                )

        except Exception as e:
            print(f"Error al cargar notificaciones: {e}")

    def create_notification_card(self, notif_id, mensaje, tipo, leida, fecha):
        color_map = {
            'success': self.theme['success'],
            'warning': self.theme['warning'],
            'danger': self.theme['danger'],
            'info': self.theme['accent']
        }

        bg_color = self.theme['card_bg'] if leida else self.theme['bg_hover']
        border_color = color_map.get(tipo, self.theme['accent'])

        card = tk.Frame(
            self.notif_container,
            bg=bg_color,
            relief='raised',
            bd=1,
            highlightbackground=border_color,
            highlightthickness=3
        )
        card.pack(fill='x', pady=5)

        left_indicator = tk.Frame(card, bg=border_color, width=5)
        left_indicator.pack(side='left', fill='y')

        content_frame = tk.Frame(card, bg=bg_color)
        content_frame.pack(side='left', fill='both', expand=True, padx=15, pady=12)

        header_frame = tk.Frame(content_frame, bg=bg_color)
        header_frame.pack(fill='x')

        tipo_label = tk.Label(
            header_frame,
            text=tipo.upper(),
            font=('Arial', 9, 'bold'),
            bg=border_color,
            fg='white',
            padx=8,
            pady=2
        )
        tipo_label.pack(side='left')

        fecha_formateada = fecha[:19] if len(fecha) > 19 else fecha
        tk.Label(
            header_frame,
            text=fecha_formateada,
            font=('Arial', 9),
            bg=bg_color,
            fg=self.theme['text_secondary']
        ).pack(side='right')

        tk.Label(
            content_frame,
            text=mensaje,
            font=('Arial', 11),
            bg=bg_color,
            fg=self.theme['text_primary'],
            wraplength=700,
            justify='left'
        ).pack(anchor='w', pady=(10, 0))

        if not leida:
            tk.Button(
                content_frame,
                text="Marcar como leída",
                font=('Arial', 9),
                bg=self.theme['accent'],
                fg='white',
                cursor='hand2',
                relief='flat',
                command=lambda: self.marcar_leida(notif_id)
            ).pack(anchor='w', pady=(10, 0), ipadx=10, ipady=4)

        tk.Button(
            content_frame,
            text="Eliminar",
            font=('Arial', 9),
            bg=self.theme['danger'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=lambda: self.eliminar_notificacion(notif_id)
        ).pack(anchor='w', pady=(5, 0), ipadx=10, ipady=4)

    def marcar_leida(self, notif_id):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            cursor.execute("UPDATE notificaciones SET leida = 1 WHERE id = ?", (notif_id,))
            conn.commit()
            self.db.close()
            self.load_notificaciones()
        except Exception as e:
            messagebox.showerror("Error", f"Error al marcar notificación: {str(e)}")

    def eliminar_notificacion(self, notif_id):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM notificaciones WHERE id = ?", (notif_id,))
            conn.commit()
            self.db.close()
            self.load_notificaciones()
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar notificación: {str(e)}")

    def marcar_todas_leidas(self):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()
            cursor.execute("UPDATE notificaciones SET leida = 1 WHERE usuario_id = ?", (self.usuario.id,))
            conn.commit()
            self.db.close()
            self.load_notificaciones()
            messagebox.showinfo("Éxito", "Todas las notificaciones marcadas como leídas")
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}")

    def limpiar_todas(self):
        if messagebox.askyesno("Confirmar", "¿Eliminar todas las notificaciones?"):
            try:
                conn = self.db.connect()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM notificaciones WHERE usuario_id = ?", (self.usuario.id,))
                conn.commit()
                self.db.close()
                self.load_notificaciones()
                messagebox.showinfo("Éxito", "Notificaciones eliminadas")
            except Exception as e:
                messagebox.showerror("Error", f"Error: {str(e)}")

    def refresh(self):
        self.load_notificaciones()

    def destroy(self):
        try:
            if hasattr(self, 'main_frame') and self.main_frame:
                self.main_frame.destroy()
        except Exception:
            pass
