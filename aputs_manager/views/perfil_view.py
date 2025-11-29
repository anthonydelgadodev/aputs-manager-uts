import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from utils.theme import Theme
from datetime import datetime

class PerfilView:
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
        self.create_profile_section()
        self.create_settings_section()
        self.create_backup_section()

    def create_header(self):
        header = tk.Frame(self.main_frame, bg=self.theme['bg_primary'])
        header.pack(fill='x', padx=20, pady=20)

        tk.Label(
            header,
            text="Mi Perfil y Configuración",
            font=('Arial', 20, 'bold'),
            bg=self.theme['bg_primary'],
            fg=self.theme['text_primary']
        ).pack(side='left')

    def create_profile_section(self):
        profile_frame = tk.LabelFrame(
            self.main_frame,
            text="Información Personal",
            font=('Arial', 12, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary'],
            relief='raised',
            bd=2
        )
        profile_frame.pack(fill='x', padx=20, pady=10)

        inner = tk.Frame(profile_frame, bg=self.theme['card_bg'])
        inner.pack(padx=30, pady=20)

        avatar_frame = tk.Frame(inner, bg=self.theme['accent'], width=100, height=100)
        avatar_frame.pack(pady=10)
        avatar_frame.pack_propagate(False)

        tk.Label(
            avatar_frame,
            text=self.usuario.nombre[0].upper() + self.usuario.apellido[0].upper(),
            font=('Arial', 36, 'bold'),
            bg=self.theme['accent'],
            fg='white'
        ).pack(expand=True)

        info_fields = [
            ("Nombre Completo", self.usuario.get_nombre_completo()),
            ("Correo Electrónico", self.usuario.correo),
            ("Código de Estudiante", self.usuario.codigo_estudiante),
            ("Rol", self.usuario.rol.upper()),
            ("Meta de APUTS", str(self.usuario.aputs_meta)),
            ("Fecha de Registro", str(self.usuario.fecha_creacion)[:10])
        ]

        for label, value in info_fields:
            row_frame = tk.Frame(inner, bg=self.theme['card_bg'])
            row_frame.pack(fill='x', pady=8)

            tk.Label(
                row_frame,
                text=f"{label}:",
                font=('Arial', 11, 'bold'),
                bg=self.theme['card_bg'],
                fg=self.theme['text_primary'],
                width=20,
                anchor='w'
            ).pack(side='left')

            tk.Label(
                row_frame,
                text=value,
                font=('Arial', 11),
                bg=self.theme['card_bg'],
                fg=self.theme['text_secondary']
            ).pack(side='left', padx=10)

        buttons_frame = tk.Frame(profile_frame, bg=self.theme['card_bg'])
        buttons_frame.pack(pady=15)

        tk.Button(
            buttons_frame,
            text="Cambiar Meta de APUTS",
            font=('Arial', 10, 'bold'),
            bg=self.theme['accent'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.cambiar_meta
        ).pack(side='left', padx=5, ipadx=15, ipady=8)

        tk.Button(
            buttons_frame,
            text="Cambiar Contraseña",
            font=('Arial', 10, 'bold'),
            bg=self.theme['warning'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.cambiar_password
        ).pack(side='left', padx=5, ipadx=15, ipady=8)

    def create_settings_section(self):
        settings_frame = tk.LabelFrame(
            self.main_frame,
            text="Configuración de Notificaciones",
            font=('Arial', 12, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary']
        )
        settings_frame.pack(fill='x', padx=20, pady=10)

        inner = tk.Frame(settings_frame, bg=self.theme['card_bg'])
        inner.pack(padx=30, pady=20)

        self.notif_var = tk.BooleanVar(value=True)
        notif_check = tk.Checkbutton(
            inner,
            text="Activar notificaciones de progreso",
            font=('Arial', 11),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary'],
            variable=self.notif_var,
            activebackground=self.theme['card_bg'],
            activeforeground=self.theme['text_primary'],
            selectcolor=self.theme['card_bg']
        )
        notif_check.pack(anchor='w', pady=5)

        tk.Button(
            inner,
            text="Guardar Configuración",
            font=('Arial', 10, 'bold'),
            bg=self.theme['success'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.guardar_config
        ).pack(pady=10, ipadx=20, ipady=8)

    def create_backup_section(self):
        backup_frame = tk.LabelFrame(
            self.main_frame,
            text="Respaldo de Base de Datos",
            font=('Arial', 12, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary']
        )
        backup_frame.pack(fill='x', padx=20, pady=10)

        inner = tk.Frame(backup_frame, bg=self.theme['card_bg'])
        inner.pack(padx=30, pady=20)

        tk.Label(
            inner,
            text="Crea y restaura copias de seguridad de tu información",
            font=('Arial', 10),
            bg=self.theme['card_bg'],
            fg=self.theme['text_secondary']
        ).pack(pady=10)

        buttons = tk.Frame(inner, bg=self.theme['card_bg'])
        buttons.pack()

        tk.Button(
            buttons,
            text="Crear Backup",
            font=('Arial', 11, 'bold'),
            bg=self.theme['success'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.crear_backup
        ).pack(side='left', padx=10, ipadx=20, ipady=10)

        tk.Button(
            buttons,
            text="Restaurar Backup",
            font=('Arial', 11, 'bold'),
            bg=self.theme['warning'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=self.restaurar_backup
        ).pack(side='left', padx=10, ipadx=20, ipady=10)

    def cambiar_meta(self):
        dialog = tk.Toplevel(self.main_frame)
        dialog.title("Cambiar Meta de APUTS")
        dialog.geometry("400x200")
        dialog.configure(bg=self.theme['card_bg'])
        dialog.transient(self.main_frame)
        dialog.grab_set()

        tk.Label(
            dialog,
            text="Nueva Meta de APUTS:",
            font=('Arial', 12, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary']
        ).pack(pady=20)

        meta_entry = tk.Entry(dialog, font=('Arial', 14), width=10, justify='center')
        meta_entry.insert(0, str(self.usuario.aputs_meta))
        meta_entry.pack(pady=10)

        def guardar():
            try:
                nueva_meta = int(meta_entry.get())
                if nueva_meta < 0:
                    raise ValueError()

                conn = self.db.connect()
                cursor = conn.cursor()
                cursor.execute("UPDATE usuarios SET aputs_meta = ? WHERE id = ?", (nueva_meta, self.usuario.id))
                conn.commit()
                self.db.close()

                self.usuario.aputs_meta = nueva_meta
                messagebox.showinfo("Éxito", "Meta actualizada correctamente")
                dialog.destroy()
                self.refresh()

            except:
                messagebox.showerror("Error", "Ingresa un número válido")

        tk.Button(
            dialog,
            text="Guardar",
            font=('Arial', 11, 'bold'),
            bg=self.theme['success'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=guardar
        ).pack(pady=20, ipadx=30, ipady=10)

    def cambiar_password(self):
        dialog = tk.Toplevel(self.main_frame)
        dialog.title("Cambiar Contraseña")
        dialog.geometry("450x300")
        dialog.configure(bg=self.theme['card_bg'])
        dialog.transient(self.main_frame)
        dialog.grab_set()

        tk.Label(
            dialog,
            text="Contraseña Actual:",
            font=('Arial', 11, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary']
        ).pack(pady=(20, 5))

        actual_entry = tk.Entry(dialog, font=('Arial', 12), show='*', width=30)
        actual_entry.pack(pady=5)

        tk.Label(
            dialog,
            text="Nueva Contraseña:",
            font=('Arial', 11, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary']
        ).pack(pady=(15, 5))

        nueva_entry = tk.Entry(dialog, font=('Arial', 12), show='*', width=30)
        nueva_entry.pack(pady=5)

        tk.Label(
            dialog,
            text="Confirmar Nueva Contraseña:",
            font=('Arial', 11, 'bold'),
            bg=self.theme['card_bg'],
            fg=self.theme['text_primary']
        ).pack(pady=(15, 5))

        confirmar_entry = tk.Entry(dialog, font=('Arial', 12), show='*', width=30)
        confirmar_entry.pack(pady=5)

        def guardar_password():
            import hashlib

            actual = actual_entry.get()
            nueva = nueva_entry.get()
            confirmar = confirmar_entry.get()

            if not all([actual, nueva, confirmar]):
                messagebox.showerror("Error", "Completa todos los campos")
                return

            actual_hash = hashlib.sha256(actual.encode()).hexdigest()
            if actual_hash != self.usuario.password:
                messagebox.showerror("Error", "Contraseña actual incorrecta")
                return

            if nueva != confirmar:
                messagebox.showerror("Error", "Las contraseñas no coinciden")
                return

            if len(nueva) < 6:
                messagebox.showerror("Error", "La contraseña debe tener al menos 6 caracteres")
                return

            nueva_hash = hashlib.sha256(nueva.encode()).hexdigest()

            conn = self.db.connect()
            cursor = conn.cursor()
            cursor.execute("UPDATE usuarios SET password = ? WHERE id = ?", (nueva_hash, self.usuario.id))
            conn.commit()
            self.db.close()

            messagebox.showinfo("Éxito", "Contraseña actualizada")
            dialog.destroy()

        tk.Button(
            dialog,
            text="Cambiar Contraseña",
            font=('Arial', 11, 'bold'),
            bg=self.theme['success'],
            fg='white',
            cursor='hand2',
            relief='flat',
            command=guardar_password
        ).pack(pady=20, ipadx=20, ipady=10)

    def guardar_config(self):
        try:
            conn = self.db.connect()
            cursor = conn.cursor()

            cursor.execute('''
                UPDATE configuracion
                SET notificaciones_activas = ?
                WHERE usuario_id = ?
            ''', (1 if self.notif_var.get() else 0, self.usuario.id))

            conn.commit()
            self.db.close()

            messagebox.showinfo("Éxito", "Configuración guardada")

        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {str(e)}")

    def crear_backup(self):
        try:
            filename = filedialog.asksaveasfilename(
                title="Guardar Backup",
                defaultextension=".db",
                filetypes=[("Database files", "*.db"), ("All files", "*.*")],
                initialfile=f"backup_aputs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            )

            if filename:
                if self.db.backup_database(filename):
                    messagebox.showinfo("Éxito", "Backup creado correctamente")
                else:
                    messagebox.showerror("Error", "No se pudo crear el backup")

        except Exception as e:
            messagebox.showerror("Error", f"Error al crear backup: {str(e)}")

    def restaurar_backup(self):
        if not messagebox.askyesno(
            "Confirmar",
            "¿Estás seguro? Esta acción sobrescribirá todos los datos actuales."
        ):
            return

        try:
            filename = filedialog.askopenfilename(
                title="Seleccionar Backup",
                filetypes=[("Database files", "*.db"), ("All files", "*.*")]
            )

            if filename:
                if self.db.restore_database(filename):
                    messagebox.showinfo("Éxito", "Backup restaurado. Reinicia la aplicación.")
                else:
                    messagebox.showerror("Error", "No se pudo restaurar el backup")

        except Exception as e:
            messagebox.showerror("Error", f"Error al restaurar: {str(e)}")

    def refresh(self):
        self.main_frame.destroy()
        self.__init__(self.parent, self.auth_controller, self.db, app=self.app)

    def destroy(self):
        try:
            if hasattr(self, 'main_frame') and self.main_frame:
                self.main_frame.destroy()
        except Exception:
            pass
