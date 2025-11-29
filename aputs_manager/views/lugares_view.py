import tkinter as tk
from tkinter import ttk, messagebox
from utils.theme import Theme

class LugaresView:
    def __init__(self, parent, auth_controller, lugar_controller, app=None):
        self.parent = parent
        self.auth_controller = auth_controller
        self.lugar_controller = lugar_controller
        self.app = app
        self.theme = Theme.get_theme('light')
        self.usuario = auth_controller.get_current_user()
        self.is_admin = self.usuario.rol == 'admin'

        self.main_frame = tk.Frame(parent, bg=self.theme['bg_primary'])
        self.main_frame.pack(fill='both', expand=True)

        self.create_header()
        if self.is_admin:
            self.create_admin_form()
        self.create_search()
        self.create_lugares_grid()

        self.load_lugares()

    def create_header(self):
        header = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        header.pack(fill='x', padx=20, pady=20)

        tk.Label(
            header,
            text="Lugares Disponibles" if not self.is_admin else "Gestión de Lugares",
            font=('Arial', 20, 'bold'),
            bg=self.theme['bg_primary'],
            fg=self.theme['text_primary']
        ).pack(side='left')

    def create_admin_form(self):
        form_frame = tk.LabelFrame(
            self.main_frame,
            text="Administrar Lugar",
            font=('Arial', 12, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary'],
            relief='raised',
            bd=2
        )
        form_frame.pack(fill='x', padx=20, pady=10)

        inner = tk.Frame(form_frame, bg=self.theme['card_bg'])
        inner.pack(padx=20, pady=15)

        fields = [
            ("Nombre:", 0, 0, 30),
            ("Descripción:", 0, 2, 40),
            ("APUTS Otorgados:", 1, 0, 10),
            ("Tipo:", 1, 2, 20),
            ("Ubicación:", 2, 0, 30),
            ("Capacidad Máxima:", 2, 2, 10)
        ]

        self.admin_entries = {}

        for label, row, col, width in fields:
            tk.Label(
                inner,
                text=label,
                font=('Arial', 10, 'bold'),
                bg=self.theme['card_bg'],
                fg=self.theme['text_primary']
            ).grid(row=row, column=col, sticky='w', padx=5, pady=5)

            entry = tk.Entry(inner, width=width, font=('Arial', 10))
            entry.grid(row=row, column=col+1, padx=5, pady=5, sticky='w')
            self.admin_entries[label] = entry

        tipos_comunes = ['Académico', 'Técnico', 'Deportivo', 'Social', 'Cultural']
        self.admin_entries["Tipo:"] = ttk.Combobox(inner, values=tipos_comunes, width=18)
        self.admin_entries["Tipo:"].grid(row=1, column=3, padx=5, pady=5, sticky='w')

        buttons = tk.Frame(form_frame, bg=self.theme['card_bg'])
        buttons.pack(pady=(0, 15))

        tk.Button(
            buttons,
            text="Guardar Lugar",
            font=('Arial', 11, 'bold'),
            bg=self.theme['success'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.guardar_lugar
        ).pack(side='left', padx=5, ipadx=15, ipady=8)

        tk.Button(
            buttons,
            text="Limpiar",
            font=('Arial', 11, 'bold'),
            bg=self.theme['text_secondary'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.limpiar_form_admin
        ).pack(side='left', padx=5, ipadx=15, ipady=8)

        self.selected_lugar_id = None

    def create_search(self):
        search_frame = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        search_frame.pack(fill='x', padx=20, pady=10)

        tk.Label(
            search_frame,
            text="Buscar:",
            font=('Arial', 11, 'bold'),
            bg=self.theme['bg_primary'],
            fg=self.theme['text_primary']
        ).pack(side='left', padx=5)

        self.search_entry = tk.Entry(search_frame, width=40, font=('Arial', 11))
        self.search_entry.pack(side='left', padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.load_lugares())

        tk.Label(
            search_frame,
            text="Tipo:",
            font=('Arial', 11, 'bold'),
            bg=self.theme['bg_primary'],
            fg=self.theme['text_primary']
        ).pack(side='left', padx=10)

        tipos = ['Todos'] + self.lugar_controller.obtener_tipos_lugar()
        self.tipo_filter = ttk.Combobox(search_frame, values=tipos, width=15, state='readonly')
        self.tipo_filter.set('Todos')
        self.tipo_filter.pack(side='left', padx=5)
        self.tipo_filter.bind('<<ComboboxSelected>>', lambda e: self.load_lugares())

    def create_lugares_grid(self):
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

        self.lugares_container = self.scrollable_frame

    def load_lugares(self):
        for widget in self.lugares_container.winfo_children():
            widget.destroy()

        filtro_texto = self.search_entry.get().strip()
        tipo_filtro = self.tipo_filter.get() if self.tipo_filter.get() != 'Todos' else ""

        lugares = self.lugar_controller.obtener_lugares(
            activos_solo=True,
            filtro_texto=filtro_texto,
            tipo_filtro=tipo_filtro
        )

        if not lugares:
            tk.Label(
                self.lugares_container,
                text="No se encontraron lugares",
                font=('Arial', 14),
                bg=self.theme['bg_primary'],
                fg=self.theme['text_secondary']
            ).pack(pady=50)
            return

        cols = 3
        for idx, lugar in enumerate(lugares):
            row = idx // cols
            col = idx % cols

            card = self.create_lugar_card(lugar)
            card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')

        for i in range(cols):
            self.lugares_container.columnconfigure(i, weight=1)

    def create_lugar_card(self, lugar):
        card = tk.Frame(
            self.lugares_container,
            bg=self.theme['card_bg'],
            relief='raised',
            bd=2
        )

        inner = tk.Frame(card, bg=self.theme['card_bg'])
        inner.pack(padx=15, pady=15, fill='both', expand=True)

        tk.Label(
            inner,
            text=lugar.nombre,
            font=('Arial', 14, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['accent'],
            wraplength=250
        ).pack(anchor='w', pady=(0, 5))

        tk.Label(
            inner,
            text=lugar.descripcion,
            font=('Arial', 10),
            bg=self.theme['card_bg'],
            fg=self.theme['text_secondary'],
            wraplength=250,
            justify='left'
        ).pack(anchor='w', pady=(0, 10))

        info_frame = tk.Frame(inner, bg=self.theme['card_bg'])
        info_frame.pack(fill='x', pady=5)

        tk.Label(
            info_frame,
            text=f"APUTS: {lugar.aputs_otorgados}",
            font=('Arial', 11, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['success']
        ).pack(side='left')

        if lugar.tipo:
            tk.Label(
                info_frame,
                text=lugar.tipo,
                font=('Arial', 9),
                bg=self.theme['accent'],
                fg='white',
                padx=8,
                pady=2
            ).pack(side='right')

        if lugar.ubicacion:
            tk.Label(
                inner,
                text=f"📍 {lugar.ubicacion}",
                font=('Arial', 9),
                bg=self.theme['card_bg'],
                fg=self.theme['text_secondary']
            ).pack(anchor='w', pady=(5, 0))

        tk.Label(
            inner,
            text=f"Capacidad: {lugar.capacidad_maxima} personas",
            font=('Arial', 9),
            bg=self.theme['card_bg'],
            fg=self.theme['text_secondary']
        ).pack(anchor='w', pady=(2, 10))

        btn_frame = tk.Frame(inner, bg=self.theme['card_bg'])
        btn_frame.pack(fill='x', pady=(10, 0))

        esta_inscrito = self.lugar_controller.esta_inscrito(self.usuario.id, lugar.id)

        if not self.is_admin:
            if esta_inscrito:
                tk.Button(
                    btn_frame,
                    text="✓ Inscrito",
                    font=('Arial', 10, 'bold'),
                    bg=self.theme['success'],
                    fg='white',
                    cursor='hand2',
                    relief='flat',
                    command=lambda l=lugar: self.desinscribir(l.id)
                ).pack(side='left', fill='x', expand=True, ipady=8)
            else:
                tk.Button(
                    btn_frame,
                    text="Inscribirse",
                    font=('Arial', 10, 'bold'),
                    bg=self.theme['accent'],
                    fg='white',
                    cursor='hand2',
                    relief='flat',
                    command=lambda l=lugar: self.inscribir(l.id)
                ).pack(side='left', fill='x', expand=True, ipady=8)
        else:
            tk.Button(
                btn_frame,
                text="Editar",
                font=('Arial', 9, 'bold'),
                bg=self.theme['warning'],
                fg='white',
                cursor='hand2',
                relief='flat',
                command=lambda l=lugar: self.editar_lugar(l)
            ).pack(side='left', fill='x', expand=True, padx=(0, 5), ipady=6)

            tk.Button(
                btn_frame,
                text="Eliminar",
                font=('Arial', 9, 'bold'),
                bg=self.theme['danger'],
                fg='white',
                cursor='hand2',
                relief='flat',
                command=lambda l=lugar: self.eliminar_lugar(l.id)
            ).pack(side='left', fill='x', expand=True, ipady=6)

        return card

    def inscribir(self, lugar_id):
        success, msg = self.lugar_controller.inscribir_usuario(self.usuario.id, lugar_id)
        if success:
            messagebox.showinfo("Éxito", msg)
            self.load_lugares()
        else:
            messagebox.showerror("Error", msg)

    def desinscribir(self, lugar_id):
        if messagebox.askyesno("Confirmar", "¿Deseas desinscribirte de este lugar?"):
            success, msg = self.lugar_controller.desinscribir_usuario(self.usuario.id, lugar_id)
            if success:
                messagebox.showinfo("Éxito", msg)
                self.load_lugares()
            else:
                messagebox.showerror("Error", msg)

    def guardar_lugar(self):
        nombre = self.admin_entries["Nombre:"].get().strip()
        descripcion = self.admin_entries["Descripción:"].get().strip()
        aputs = self.admin_entries["APUTS Otorgados:"].get().strip()
        tipo = self.admin_entries["Tipo:"].get().strip()
        ubicacion = self.admin_entries["Ubicación:"].get().strip()
        capacidad = self.admin_entries["Capacidad Máxima:"].get().strip()

        if not all([nombre, descripcion, aputs, capacidad]):
            messagebox.showerror("Error", "Completa los campos obligatorios")
            return

        try:
            aputs = int(aputs)
            capacidad = int(capacidad)
        except:
            messagebox.showerror("Error", "APUTS y capacidad deben ser números")
            return

        if self.selected_lugar_id:
            success, msg = self.lugar_controller.actualizar_lugar(
                self.selected_lugar_id, nombre, descripcion, aputs, tipo, ubicacion, capacidad
            )
        else:
            success, msg = self.lugar_controller.crear_lugar(
                nombre, descripcion, aputs, tipo, ubicacion, capacidad
            )

        if success:
            messagebox.showinfo("Éxito", "Lugar guardado")
            self.limpiar_form_admin()
            self.load_lugares()
        else:
            messagebox.showerror("Error", msg)

    def editar_lugar(self, lugar):
        self.selected_lugar_id = lugar.id
        self.admin_entries["Nombre:"].delete(0, tk.END)
        self.admin_entries["Nombre:"].insert(0, lugar.nombre)
        self.admin_entries["Descripción:"].delete(0, tk.END)
        self.admin_entries["Descripción:"].insert(0, lugar.descripcion)
        self.admin_entries["APUTS Otorgados:"].delete(0, tk.END)
        self.admin_entries["APUTS Otorgados:"].insert(0, lugar.aputs_otorgados)
        self.admin_entries["Tipo:"].set(lugar.tipo)
        self.admin_entries["Ubicación:"].delete(0, tk.END)
        self.admin_entries["Ubicación:"].insert(0, lugar.ubicacion)
        self.admin_entries["Capacidad Máxima:"].delete(0, tk.END)
        self.admin_entries["Capacidad Máxima:"].insert(0, lugar.capacidad_maxima)

    def eliminar_lugar(self, lugar_id):
        if messagebox.askyesno("Confirmar", "¿Eliminar este lugar?"):
            success, msg = self.lugar_controller.eliminar_lugar(lugar_id)
            if success:
                messagebox.showinfo("Éxito", msg)
                self.load_lugares()
            else:
                messagebox.showerror("Error", msg)

    def limpiar_form_admin(self):
        self.selected_lugar_id = None
        for entry in self.admin_entries.values():
            if isinstance(entry, tk.Entry):
                entry.delete(0, tk.END)
            elif isinstance(entry, ttk.Combobox):
                entry.set('')

    def refresh(self):
        self.load_lugares()

    def destroy(self):
        try:
            if hasattr(self, 'main_frame') and self.main_frame:
                self.main_frame.destroy()
        except Exception:
            pass
