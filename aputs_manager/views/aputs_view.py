import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from utils.theme import Theme

class AputsView:
    def __init__(self, parent, auth_controller, aput_controller, lugar_controller, app=None):
        self.parent = parent
        self.auth_controller = auth_controller
        self.aput_controller = aput_controller
        self.lugar_controller = lugar_controller
        self.app = app
        self.theme = Theme.get_theme('light')
        self.usuario = auth_controller.get_current_user()
        self.selected_aput_id = None

        self.main_frame = tk.Frame(parent, bg=self.theme['bg_primary'])
        self.main_frame.pack(fill='both', expand=True)

        self.create_header()
        self.create_form()
        self.create_filters()
        self.create_table()

        self.load_aputs()

    def create_header(self):
        header = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        header.pack(fill='x', padx=20, pady=20)

        tk.Label(
            header,
            text="Gestión de APUTS",
            font=('Arial', 20, 'bold'),
            bg=self.theme['bg_primary'],
            fg=self.theme['text_primary']
        ).pack(side='left')

    def create_form(self):
        form_frame = tk.LabelFrame(
            self.main_frame,
            text="Registrar/Editar APUT",
            font=('Arial', 12, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary'],
            relief='raised',
            bd=2
        )
        form_frame.pack(fill='x', padx=20, pady=10)

        inner_frame = tk.Frame(form_frame, bg=self.theme['card_bg'])
        inner_frame.pack(padx=20, pady=15)

        lugares = self.lugar_controller.obtener_lugares()
        lugar_nombres = [f"{l.nombre} ({l.aputs_otorgados} APUTS)" for l in lugares]
        self.lugares_dict = {f"{l.nombre} ({l.aputs_otorgados} APUTS)": l.id for l in lugares}

        tk.Label(inner_frame, text="Lugar:", font=('Arial', 10, 'bold'),
                 bg=self.theme['card_bg'], fg=self.theme['text_primary']).grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.lugar_combo = ttk.Combobox(inner_frame, values=lugar_nombres, width=30, state='readonly')
        self.lugar_combo.grid(row=0, column=1, padx=5, pady=5)
        self.lugar_combo.bind('<<ComboboxSelected>>', self.on_lugar_selected)

        tk.Label(inner_frame, text="Cantidad APUTS:", font=('Arial', 10, 'bold'),
                 bg=self.theme['card_bg'], fg=self.theme['text_primary']).grid(row=0, column=2, sticky='w', padx=5, pady=5)
        self.cantidad_entry = tk.Entry(inner_frame, width=15, font=('Arial', 10))
        self.cantidad_entry.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(inner_frame, text="Fecha:", font=('Arial', 10, 'bold'),
                 bg=self.theme['card_bg'], fg=self.theme['text_primary']).grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.fecha_entry = tk.Entry(inner_frame, width=30, font=('Arial', 10))
        self.fecha_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.fecha_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(inner_frame, text="Semestre:", font=('Arial', 10, 'bold'),
                 bg=self.theme['card_bg'], fg=self.theme['text_primary']).grid(row=1, column=2, sticky='w', padx=5, pady=5)
        semestres = ['2024-1', '2024-2', '2025-1', '2025-2']
        self.semestre_combo = ttk.Combobox(inner_frame, values=semestres, width=13, state='readonly')
        self.semestre_combo.set(semestres[1])
        self.semestre_combo.grid(row=1, column=3, padx=5, pady=5)

        tk.Label(inner_frame, text="Observaciones:", font=('Arial', 10, 'bold'),
                 bg=self.theme['card_bg'], fg=self.theme['text_primary']).grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.observaciones_entry = tk.Entry(inner_frame, width=80, font=('Arial', 10))
        self.observaciones_entry.grid(row=2, column=1, columnspan=3, padx=5, pady=5, sticky='ew')

        buttons_frame = tk.Frame(form_frame, bg=self.theme['card_bg'])
        buttons_frame.pack(pady=(0, 15))

        tk.Button(
            buttons_frame,
            text="Guardar APUT",
            font=('Arial', 11, 'bold'),
            bg=self.theme['success'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.guardar_aput
        ).pack(side='left', padx=5, ipadx=20, ipady=8)

        tk.Button(
            buttons_frame,
            text="Limpiar",
            font=('Arial', 11, 'bold'),
            bg=self.theme['text_secondary'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.limpiar_formulario
        ).pack(side='left', padx=5, ipadx=20, ipady=8)

        tk.Button(
            buttons_frame,
            text="Eliminar",
            font=('Arial', 11, 'bold'),
            bg=self.theme['danger'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.eliminar_aput
        ).pack(side='left', padx=5, ipadx=20, ipady=8)

    def create_filters(self):
        filter_frame = tk.LabelFrame(
            self.main_frame,
            text="Filtros de Búsqueda",
            font=('Arial', 11, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary']
        )
        filter_frame.pack(fill='x', padx=20, pady=10)

        inner = tk.Frame(filter_frame, bg=self.theme['card_bg'])
        inner.pack(padx=15, pady=10)

        tk.Label(inner, text="Semestre:", bg=self.theme['card_bg']).grid(row=0, column=0, padx=5)
        self.filter_semestre = ttk.Combobox(inner, values=['Todos', '2024-1', '2024-2', '2025-1', '2025-2'], width=12)
        self.filter_semestre.set('Todos')
        self.filter_semestre.grid(row=0, column=1, padx=5)

        tk.Label(inner, text="Tipo Lugar:", bg=self.theme['card_bg']).grid(row=0, column=2, padx=5)
        tipos = ['Todos'] + self.lugar_controller.obtener_tipos_lugar()
        self.filter_tipo = ttk.Combobox(inner, values=tipos, width=15)
        self.filter_tipo.set('Todos')
        self.filter_tipo.grid(row=0, column=3, padx=5)

        tk.Button(
            inner,
            text="Aplicar Filtros",
            font=('Arial', 10, 'bold'),
            bg=self.theme['accent'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.load_aputs
        ).grid(row=0, column=4, padx=10, ipadx=15, ipady=5)

    def create_table(self):
        table_frame = tk.Frame(self.main_frame, bg=self.theme['card_bg'], relief='raised', bd=1)
        table_frame.pack(fill='both', expand=True, padx=20, pady=10)

        scrollbar_y = tk.Scrollbar(table_frame)
        scrollbar_y.pack(side='right', fill='y')

        scrollbar_x = tk.Scrollbar(table_frame, orient='horizontal')
        scrollbar_x.pack(side='bottom', fill='x')

        columns = ('ID', 'Fecha', 'Lugar', 'Tipo', 'Cantidad', 'Semestre', 'Observaciones')
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        widths = [50, 100, 200, 100, 80, 80, 250]
        for col, width in zip(columns, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor='center' if col in ['ID', 'Cantidad'] else 'w')

        self.tree.pack(fill='both', expand=True, padx=5, pady=5)
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)

        self.tree.bind('<ButtonRelease-1>', self.on_tree_select)
        self.tree.bind('<Double-Button-1>', self.on_tree_double_click)

    def on_lugar_selected(self, event):
        lugar_sel = self.lugar_combo.get()
        lugar_id = self.lugares_dict.get(lugar_sel)
        if lugar_id:
            lugar = self.lugar_controller.obtener_lugar(lugar_id)
            if lugar:
                self.cantidad_entry.delete(0, tk.END)
                self.cantidad_entry.insert(0, str(lugar.aputs_otorgados))

    def guardar_aput(self):
        lugar_sel = self.lugar_combo.get()
        cantidad = self.cantidad_entry.get().strip()
        fecha = self.fecha_entry.get().strip()
        semestre = self.semestre_combo.get()
        observaciones = self.observaciones_entry.get().strip()

        if not lugar_sel or not cantidad or not fecha or not semestre:
            messagebox.showerror("Error", "Completa todos los campos obligatorios")
            return

        try:
            cantidad = int(cantidad)
            if cantidad <= 0:
                raise ValueError()
        except:
            messagebox.showerror("Error", "La cantidad debe ser un número positivo")
            return

        lugar_id = self.lugares_dict.get(lugar_sel)

        if self.selected_aput_id:
            success, msg = self.aput_controller.actualizar_aput(
                self.selected_aput_id, cantidad, fecha, semestre, observaciones
            )
        else:
            success, msg = self.aput_controller.crear_aput(
                self.usuario.id, lugar_id, cantidad, fecha, semestre, observaciones
            )

        if success:
            messagebox.showinfo("Éxito", "APUT guardado correctamente")
            self.limpiar_formulario()
            self.load_aputs()
        else:
            messagebox.showerror("Error", msg)

    def eliminar_aput(self):
        if not self.selected_aput_id:
            messagebox.showwarning("Advertencia", "Selecciona un APUT para eliminar")
            return

        if messagebox.askyesno("Confirmar", "¿Estás seguro de eliminar este APUT?"):
            success, msg = self.aput_controller.eliminar_aput(self.selected_aput_id)
            if success:
                messagebox.showinfo("Éxito", "APUT eliminado")
                self.limpiar_formulario()
                self.load_aputs()
            else:
                messagebox.showerror("Error", msg)

    def load_aputs(self):
        filtros = {}
        if self.filter_semestre.get() != 'Todos':
            filtros['semestre'] = self.filter_semestre.get()
        if self.filter_tipo.get() != 'Todos':
            filtros['lugar_tipo'] = self.filter_tipo.get()

        aputs = self.aput_controller.obtener_aputs_usuario(self.usuario.id, filtros)

        self.tree.delete(*self.tree.get_children())

        for aput in aputs:
            self.tree.insert('', 'end', values=(
                aput['id'],
                aput['fecha'],
                aput.get('lugar_nombre', 'N/A'),
                aput.get('lugar_tipo', 'N/A'),
                aput['cantidad'],
                aput.get('semestre', ''),
                aput.get('observaciones', '')
            ))

    def on_tree_select(self, event):
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']
            self.selected_aput_id = values[0]

    def on_tree_double_click(self, event):
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']

            self.selected_aput_id = values[0]

            for key, val in self.lugares_dict.items():
                if values[2] in key:
                    self.lugar_combo.set(key)
                    break

            self.cantidad_entry.delete(0, tk.END)
            self.cantidad_entry.insert(0, values[4])

            self.fecha_entry.delete(0, tk.END)
            self.fecha_entry.insert(0, values[1])

            self.semestre_combo.set(values[5])

            self.observaciones_entry.delete(0, tk.END)
            self.observaciones_entry.insert(0, values[6])

    def limpiar_formulario(self):
        self.selected_aput_id = None
        self.lugar_combo.set('')
        self.cantidad_entry.delete(0, tk.END)
        self.fecha_entry.delete(0, tk.END)
        self.fecha_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.semestre_combo.set('2024-2')
        self.observaciones_entry.delete(0, tk.END)

    def refresh(self):
        self.load_aputs()

    def destroy(self):
        try:
            if hasattr(self, 'main_frame') and self.main_frame:
                self.main_frame.destroy()
        except Exception:
            pass
