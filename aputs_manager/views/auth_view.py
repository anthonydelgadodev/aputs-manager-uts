import tkinter as tk
from tkinter import ttk, messagebox
from utils.theme import Theme

class AuthView:
    def __init__(self, root, auth_controller, on_login_success):
        self.root = root
        self.auth_controller = auth_controller
        self.on_login_success = on_login_success
        self.theme = Theme.get_theme('light')
        self.current_frame = None

        self.show_login()

    def show_login(self):
        if self.current_frame:
            self.current_frame.destroy()

        self.current_frame = tk.Frame(self.root, bg=self.theme['bg_primary'])
        self.current_frame.pack(fill='both', expand=True)

        container = tk.Frame(self.current_frame, bg=self.theme['card_bg'], relief='raised', bd=2)
        container.place(relx=0.5, rely=0.5, anchor='center', width=400, height=500)

        tk.Label(
            container,
            text="APUTS Manager",
            font=('Arial', 28, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['accent']
        ).pack(pady=(40, 10))

        tk.Label(
            container,
            text="Sistema de Gestión de APUTS - UTS",
            font=('Arial', 11),
            bg=self.theme['card_bg'],
            fg=self.theme['text_secondary']
        ).pack(pady=(0, 40))

        form_frame = tk.Frame(container, bg=self.theme['card_bg'])
        form_frame.pack(padx=40, fill='x')

        tk.Label(
            form_frame,
            text="Correo Electrónico",
            font=('Arial', 10, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary']
        ).pack(anchor='w', pady=(10, 5))

        self.correo_entry = tk.Entry(form_frame, font=('Arial', 11), bg=self.theme['input_bg'])
        self.correo_entry.pack(fill='x', ipady=8)

        tk.Label(
            form_frame,
            text="Contraseña",
            font=('Arial', 10, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary']
        ).pack(anchor='w', pady=(20, 5))

        self.password_entry = tk.Entry(form_frame, font=('Arial', 11), show='*', bg=self.theme['input_bg'])
        self.password_entry.pack(fill='x', ipady=8)
        self.password_entry.bind('<Return>', lambda e: self.login())

        btn_login = tk.Button(
            form_frame,
            text="Iniciar Sesión",
            font=('Arial', 12, 'bold'),
            bg=self.theme['accent'],
            fg='white',
            activebackground=self.theme['accent_hover'],
            activeforeground='white',
            cursor='hand2',
            relief='flat',
            command=self.login
        )
        btn_login.pack(fill='x', pady=(30, 10), ipady=10)

        tk.Button(
            form_frame,
            text="¿No tienes cuenta? Regístrate",
            font=('Arial', 10),
            bg=self.theme['card_bg'],
            fg=self.theme['accent'],
            activebackground=self.theme['card_bg'],
            activeforeground=self.theme['accent_hover'],
            cursor='hand2',
            relief='flat',
            bd=0,
            command=self.show_register
        ).pack(pady=(10, 0))

    def show_register(self):
        if self.current_frame:
            self.current_frame.destroy()

        self.current_frame = tk.Frame(self.root, bg=self.theme['bg_primary'])
        self.current_frame.pack(fill='both', expand=True)

        container = tk.Frame(self.current_frame, bg=self.theme['card_bg'], relief='raised', bd=2)
        container.place(relx=0.5, rely=0.5, anchor='center', width=450, height=600)

        tk.Label(
            container,
            text="Crear Cuenta",
            font=('Arial', 24, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['accent']
        ).pack(pady=(30, 30))

        form_frame = tk.Frame(container, bg=self.theme['card_bg'])
        form_frame.pack(padx=40, fill='x')

        fields = [
            ("Nombre", False),
            ("Apellido", False),
            ("Código de Estudiante", False),
            ("Correo Electrónico", False),
            ("Contraseña", True)
        ]

        self.register_entries = {}

        for label_text, is_password in fields:
            tk.Label(
                form_frame,
                text=label_text,
                font=('Arial', 10, 'bold'),
                bg=self.theme['card_bg'],
                fg=self.theme['text_primary']
            ).pack(anchor='w', pady=(10, 3))

            entry = tk.Entry(
                form_frame,
                font=('Arial', 11),
                show='*' if is_password else '',
                bg=self.theme['input_bg']
            )
            entry.pack(fill='x', ipady=6)
            self.register_entries[label_text] = entry

        btn_register = tk.Button(
            form_frame,
            text="Registrarse",
            font=('Arial', 12, 'bold'),
            bg=self.theme['success'],
            fg='white',
            activebackground='#157347',
            activeforeground='white',
            cursor='hand2',
            relief='flat',
            command=self.register
        )
        btn_register.pack(fill='x', pady=(25, 10), ipady=10)

        tk.Button(
            form_frame,
            text="← Volver al inicio de sesión",
            font=('Arial', 10),
            bg=self.theme['card_bg'],
            fg=self.theme['accent'],
            activebackground=self.theme['card_bg'],
            activeforeground=self.theme['accent_hover'],
            cursor='hand2',
            relief='flat',
            bd=0,
            command=self.show_login
        ).pack(pady=(5, 0))

    def login(self):
        correo = self.correo_entry.get().strip()
        password = self.password_entry.get()

        if not correo or not password:
            messagebox.showerror("Error", "Por favor completa todos los campos")
            return

        success, result = self.auth_controller.login(correo, password)

        if success:
            messagebox.showinfo("Éxito", f"Bienvenido {result.nombre}")
            self.on_login_success()
        else:
            messagebox.showerror("Error", result)

    def register(self):
        nombre = self.register_entries["Nombre"].get().strip()
        apellido = self.register_entries["Apellido"].get().strip()
        codigo = self.register_entries["Código de Estudiante"].get().strip()
        correo = self.register_entries["Correo Electrónico"].get().strip()
        password = self.register_entries["Contraseña"].get()

        if not all([nombre, apellido, codigo, correo, password]):
            messagebox.showerror("Error", "Por favor completa todos los campos")
            return

        if len(password) < 6:
            messagebox.showerror("Error", "La contraseña debe tener al menos 6 caracteres")
            return

        success, message = self.auth_controller.register(nombre, apellido, correo, password, codigo)

        if success:
            messagebox.showinfo("Éxito", message)
            self.show_login()
        else:
            messagebox.showerror("Error", message)

    def destroy(self):
        if self.current_frame:
            self.current_frame.destroy()
