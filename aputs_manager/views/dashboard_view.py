import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from utils.theme import Theme

class DashboardView:
    def __init__(self, parent, auth_controller, aput_controller, lugar_controller, app=None):
        self.parent = parent
        self.auth_controller = auth_controller
        self.aput_controller = aput_controller
        self.lugar_controller = lugar_controller
        self.app = app
        self.current_theme = 'light'
        self.theme = Theme.get_theme(self.current_theme)
        self.usuario = auth_controller.get_current_user()

        self.main_frame = tk.Frame(parent, bg=self.theme['bg_primary'])
        self.main_frame.pack(fill='both', expand=True)

        self.create_header()
        self.create_stats_panel()
        self.create_quick_actions()
        self.create_recent_activity()

        self.load_dashboard_data()

    def create_header(self):
        header = tk.Frame(self.main_frame, bg=self.theme['accent'], height=70)
        header.pack(fill='x')
        header.pack_propagate(False)

        tk.Label(
            header,
            text=f"Bienvenido, {self.usuario.nombre} {self.usuario.apellido}",
            font=('Arial', 18, 'bold'),
            bg=self.theme['accent'],
            fg='white'
        ).pack(side='left', padx=20, pady=15)

        if self.usuario.rol == 'admin':
            tk.Label(
                header,
                text="👑 ADMINISTRADOR",
                font=('Arial', 11, 'bold'),
                bg=self.theme['warning'],
                fg='white',
                padx=10,
                pady=5
            ).pack(side='left')

        tk.Label(
            header,
            text=datetime.now().strftime("%d/%m/%Y"),
            font=('Arial', 12),
            bg=self.theme['accent'],
            fg='white'
        ).pack(side='right', padx=20)

    def create_stats_panel(self):
        stats_container = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        stats_container.pack(fill='x', padx=20, pady=20)

        self.stat_cards = {}
        stats_info = [
            ('total', 'APUTS Totales', self.theme['accent']),
            ('faltantes', 'APUTS Faltantes', self.theme['warning']),
            ('progreso', 'Progreso', self.theme['success']),
            ('semana', 'Esta Semana', '#6f42c1')
        ]

        for idx, (key, label, color) in enumerate(stats_info):
            card = tk.Frame(stats_container, bg=color, relief='raised', bd=2)
            card.grid(row=0, column=idx, padx=10, pady=10, sticky='nsew')
            stats_container.columnconfigure(idx, weight=1)

            value_label = tk.Label(
                card,
                text="0",
                font=('Arial', 32, 'bold'),
                bg=color,
                fg='white'
            )
            value_label.pack(pady=(20, 5))

            tk.Label(
                card,
                text=label,
                font=('Arial', 11),
                bg=color,
                fg='white'
            ).pack(pady=(0, 20))

            self.stat_cards[key] = value_label

    def create_quick_actions(self):
        actions_frame = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        actions_frame.pack(fill='x', padx=20, pady=10)

        tk.Label(
            actions_frame,
            text="Acciones Rápidas",
            font=('Arial', 16, 'bold'),
            bg=self.theme['bg_primary'],
            fg=self.theme['text_primary']
        ).pack(anchor='w', pady=(0, 15))

        buttons_frame = tk.Frame(actions_frame, bg=self.theme['bg_primary'])
        buttons_frame.pack(fill='x')

        actions = [
            ("Registrar APUTS", self.theme['accent'], lambda: self.app.show_view('aputs') if self.app else None),
            ("Ver Lugares", self.theme['success'], lambda: self.app.show_view('lugares') if self.app else None),
            ("Mis Estadísticas", '#6f42c1', lambda: self.app.show_view('estadisticas') if self.app else None),
            ("Mi Perfil", '#fd7e14', lambda: self.app.show_view('perfil') if self.app else None)
        ]

        for idx, (text, color, command) in enumerate(actions):
            btn = tk.Button(
                buttons_frame,
                text=text,
                font=('Arial', 12, 'bold'),
                bg=color,
                fg='white',
                activebackground=color,
                activeforeground='white',
                cursor='hand2',
                relief='flat',
                command=command
            )
            btn.grid(row=0, column=idx, padx=5, sticky='ew', ipady=15)
            buttons_frame.columnconfigure(idx, weight=1)

    def create_recent_activity(self):
        activity_frame = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        activity_frame.pack(fill='both', expand=True, padx=20, pady=20)

        tk.Label(
            activity_frame,
            text="Actividad Reciente",
            font=('Arial', 16, 'bold'),
            bg=self.theme['bg_primary'],
            fg=self.theme['text_primary']
        ).pack(anchor='w', pady=(0, 15))

        table_frame = tk.Frame(activity_frame, bg=self.theme['card_bg'], relief='raised', bd=1)
        table_frame.pack(fill='both', expand=True)

        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side='right', fill='y')

        columns = ('Fecha', 'Lugar', 'APUTS', 'Semestre')
        self.activity_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set,
            height=8
        )

        for col in columns:
            self.activity_tree.heading(col, text=col)
            self.activity_tree.column(col, width=150, anchor='center')

        self.activity_tree.pack(fill='both', expand=True, padx=10, pady=10)
        scrollbar.config(command=self.activity_tree.yview)

    def load_dashboard_data(self):
        stats = self.aput_controller.obtener_estadisticas(self.usuario.id)

        if stats:
            self.stat_cards['total'].config(text=str(stats['total']))
            self.stat_cards['faltantes'].config(text=str(stats['faltantes']))
            self.stat_cards['progreso'].config(text=f"{stats['progreso']}%")
            self.stat_cards['semana'].config(text=str(stats['semana']))

        aputs_recientes = self.aput_controller.obtener_aputs_usuario(self.usuario.id)
        self.activity_tree.delete(*self.activity_tree.get_children())

        for aput in aputs_recientes[:10]:
            self.activity_tree.insert('', 'end', values=(
                aput['fecha'],
                aput.get('lugar_nombre', 'N/A'),
                aput['cantidad'],
                aput.get('semestre', 'N/A')
            ))

    def refresh(self):
        self.load_dashboard_data()

    def toggle_theme(self):
        self.current_theme = 'dark' if self.current_theme == 'light' else 'light'
        self.theme = Theme.get_theme(self.current_theme)
        self.main_frame.destroy()
        self.__init__(self.parent, self.auth_controller, self.aput_controller, self.lugar_controller, app=self.app)

    def destroy(self):
        try:
            if hasattr(self, 'main_frame') and self.main_frame:
                self.main_frame.destroy()
        except Exception:
            pass
