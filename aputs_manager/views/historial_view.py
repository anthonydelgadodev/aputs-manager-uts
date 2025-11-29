import tkinter as tk
from tkinter import ttk
from utils.theme import Theme

class HistorialView:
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
        self.create_filter()
        self.create_table()

        self.load_historial()

    def create_header(self):
        header = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        header.pack(fill='x', padx=20, pady=20)

        tk.Label(
            header,
            text="Historial de Actividades",
            font=('Arial', 20, 'bold'),
            bg=self.theme['bg_primary'],
            fg=self.theme['text_primary']
        ).pack(side='left')

        tk.Button(
            header,
            text="Actualizar",
            font=('Arial', 10, 'bold'),
            bg=self.theme['accent'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.load_historial
        ).pack(side='right', ipadx=15, ipady=8)

    def create_filter(self):
        filter_frame = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        filter_frame.pack(fill='x', padx=20, pady=10)

        tk.Label(
            filter_frame,
            text="Filtrar por acción:",
            font=('Arial', 11),
            bg=self.theme['bg_primary'],
            fg=self.theme['text_primary']
        ).pack(side='left', padx=10)

        acciones = ['Todas', 'Inicio de sesión', 'Cierre de sesión', 'APUT creado', 'Inscripción', 'Desinscripción', 'Registro']
        self.filter_combo = ttk.Combobox(filter_frame, values=acciones, width=20, state='readonly')
        self.filter_combo.set('Todas')
        self.filter_combo.pack(side='left', padx=5)
        self.filter_combo.bind('<<ComboboxSelected>>', lambda e: self.load_historial())

        tk.Label(
            filter_frame,
            text="Buscar:",
            font=('Arial', 11),
            bg=self.theme['bg_primary'],
            fg=self.theme['text_primary']
        ).pack(side='left', padx=10)

        self.search_entry = tk.Entry(filter_frame, font=('Arial', 11), width=30)
        self.search_entry.pack(side='left', padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.load_historial())

    def create_table(self):
        table_frame = tk.Frame(self.main_frame, bg=self.theme['card_bg'], relief='raised', bd=1)
        table_frame.pack(fill='both', expand=True, padx=20, pady=10)

        scrollbar_y = tk.Scrollbar(table_frame)
        scrollbar_y.pack(side='right', fill='y')

        scrollbar_x = tk.Scrollbar(table_frame, orient='horizontal')
        scrollbar_x.pack(side='bottom', fill='x')

        columns = ('ID', 'Fecha', 'Acción', 'Detalle')
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        widths = [60, 180, 150, 400]
        for col, width in zip(columns, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor='center' if col == 'ID' else 'w')

        self.tree.pack(fill='both', expand=True, padx=5, pady=5)
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)

        style = ttk.Style()
        style.configure("Treeview", rowheight=30)

    def load_historial(self):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            query = '''
                SELECT id, fecha, accion, detalle
                FROM historial
                WHERE usuario_id = ?
            '''
            params = [self.usuario.id]

            filtro_accion = self.filter_combo.get()
            if filtro_accion != 'Todas':
                query += " AND accion = ?"
                params.append(filtro_accion)

            busqueda = self.search_entry.get().strip()
            if busqueda:
                query += " AND (accion LIKE ? OR detalle LIKE ?)"
                params.extend([f"%{busqueda}%", f"%{busqueda}%"])

            query += " ORDER BY fecha DESC LIMIT 200"

            cursor.execute(query, params)
            rows = cursor.fetchall()
            self.db.close()

            self.tree.delete(*self.tree.get_children())

            for row in rows:
                fecha_formateada = row['fecha'][:19] if len(row['fecha']) > 19 else row['fecha']
                self.tree.insert('', 'end', values=(
                    row['id'],
                    fecha_formateada,
                    row['accion'],
                    row['detalle']
                ))

        except Exception as e:
            print(f"Error al cargar historial: {e}")

    def refresh(self):
        self.load_historial()

    def destroy(self):
        try:
            if hasattr(self, 'main_frame') and self.main_frame:
                self.main_frame.destroy()
        except Exception:
            pass
