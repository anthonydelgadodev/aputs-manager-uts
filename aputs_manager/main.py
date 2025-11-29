import tkinter as tk
from tkinter import messagebox
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.database import Database
from controllers.auth_controller import AuthController
from controllers.aput_controller import AputController
from controllers.lugar_controller import LugarController
from views.auth_view import AuthView
from views.dashboard_view import DashboardView
from views.aputs_view import AputsView
from views.lugares_view import LugaresView
from views.estadisticas_view import EstadisticasView
from views.perfil_view import PerfilView
from views.historial_view import HistorialView
from views.notificaciones_view import NotificacionesView
from utils.theme import Theme

class AputsManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("APUTS Manager - UTS")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)

        self.current_theme = 'light'
        self.theme = Theme.get_theme(self.current_theme)

        self.db = Database()
        self.auth_controller = AuthController(self.db)
        self.aput_controller = AputController(self.db)
        self.lugar_controller = LugarController(self.db)

        self.current_view = None
        self.main_container = None
        self.sidebar = None
        self._debug_view_borders = True

        self.root.configure(bg=self.theme['bg_primary'])

        self.show_login()

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def show_login(self):
        if self.main_container:
            self.main_container.destroy()
        if self.sidebar:
            self.sidebar.destroy()

        AuthView(self.root, self.auth_controller, self.on_login_success)

    def on_login_success(self):
        self.show_main_app()

    def show_main_app(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.create_sidebar()
        self.create_main_container()

        self.show_view('dashboard')

    def create_sidebar(self):
        self.sidebar = tk.Frame(self.root, bg=self.theme['bg_secondary'], width=220)
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)

        header = tk.Frame(self.sidebar, bg=self.theme['accent'], height=70)
        header.pack(fill='x')
        header.pack_propagate(False)

        tk.Label(
            header,
            text="APUTS Manager",
            font=('Arial', 16, 'bold'),
            bg=self.theme['accent'],
            fg='white'
        ).pack(expand=True)

        menu_frame = tk.Frame(self.sidebar, bg=self.theme['bg_secondary'])
        menu_frame.pack(fill='both', expand=True, pady=20)

        usuario = self.auth_controller.get_current_user()
        is_admin = usuario.rol == 'admin'

        menu_items = [
            ('Dashboard', 'dashboard', '🏠'),
            ('Mis APUTS', 'aputs', '📝'),
            ('Lugares', 'lugares', '📍'),
            ('Estadísticas', 'estadisticas', '📊'),
            ('Historial', 'historial', '📜'),
            ('Notificaciones', 'notificaciones', '🔔'),
            ('Mi Perfil', 'perfil', '👤'),
        ]

        for label, view_name, icon in menu_items:
            self.create_menu_button(menu_frame, f"{icon} {label}", view_name)

        separator = tk.Frame(menu_frame, bg=self.theme['border'], height=2)
        separator.pack(fill='x', padx=10, pady=10)

        self.create_menu_button(menu_frame, "🌓 Cambiar Tema", 'toggle_theme', self.toggle_theme)

        footer = tk.Frame(self.sidebar, bg=self.theme['bg_secondary'])
        footer.pack(side='bottom', fill='x', pady=10)

        tk.Button(
            footer,
            text="🚪 Cerrar Sesión",
            font=('Arial', 11, 'bold'),
            bg=self.theme['danger'],
            fg='white',
            activebackground='#bd2130',
            activeforeground='white',
            cursor='hand2',
            relief='flat',
            command=self.logout
        ).pack(fill='x', padx=15, ipady=10)

        tk.Label(
            footer,
            text=f"v1.0 - {usuario.get_nombre_completo()}",
            font=('Arial', 8),
            bg=self.theme['bg_secondary'],
            fg=self.theme['text_secondary']
        ).pack(pady=(10, 5))

    def create_menu_button(self, parent, text, view_name, custom_command=None):
        btn = tk.Button(
            parent,
            text=text,
            font=('Arial', 11),
            bg=self.theme['bg_secondary'],
            fg=self.theme['text_primary'],
            activebackground=self.theme['bg_hover'],
            activeforeground=self.theme['text_primary'],
            cursor='hand2',
            relief='flat',
            anchor='w',
            padx=20,
            command=custom_command if custom_command else lambda: self.show_view(view_name)
        )
        btn.pack(fill='x', pady=2)

        btn.bind('<Enter>', lambda e: btn.config(bg=self.theme['bg_hover']))
        btn.bind('<Leave>', lambda e: btn.config(bg=self.theme['bg_secondary']))

    def create_main_container(self):
        self.main_container = tk.Frame(self.root, bg=self.theme['bg_primary'])
        self.main_container.pack(side='left', fill='both', expand=True)
        if self._debug_view_borders:
            try:
                self.main_container.config(highlightthickness=2, highlightbackground='blue')
            except Exception:
                pass

    def show_view(self, view_name):
        if self.current_view:
            try:
                self.current_view.destroy()
            except Exception:
                pass

        # Remove any existing child frames in main_container to avoid stacking overlays
        try:
            for child in list(self.main_container.winfo_children()):
                child.destroy()
        except Exception:
            pass

        view_frame = tk.Frame(self.main_container, bg=self.theme['bg_primary'])
        view_frame.pack(fill='both', expand=True)
        if self._debug_view_borders:
            try:
                view_frame.config(highlightthickness=2, highlightbackground='red')
            except Exception:
                pass
        # Ensure the newly created view is raised and geometry is recalculated so it's visible
        try:
            view_frame.lift()
            view_frame.update_idletasks()
            if self.main_container:
                self.main_container.update_idletasks()
            if self.root:
                self.root.update_idletasks()
        except Exception:
            pass

        print(f"[DEBUG] show_view: creating view '{view_name}'")
        import traceback
        try:
            if view_name == 'dashboard':
                self.current_view = DashboardView(view_frame, self.auth_controller, self.aput_controller, self.lugar_controller, app=self)
            elif view_name == 'aputs':
                self.current_view = AputsView(view_frame, self.auth_controller, self.aput_controller, self.lugar_controller, app=self)
            elif view_name == 'lugares':
                self.current_view = LugaresView(view_frame, self.auth_controller, self.lugar_controller, app=self)
            elif view_name == 'estadisticas':
                self.current_view = EstadisticasView(view_frame, self.auth_controller, self.aput_controller, app=self)
            elif view_name == 'perfil':
                self.current_view = PerfilView(view_frame, self.auth_controller, self.db, app=self)
            elif view_name == 'historial':
                self.current_view = HistorialView(view_frame, self.auth_controller, self.db, app=self)
            elif view_name == 'notificaciones':
                self.current_view = NotificacionesView(view_frame, self.auth_controller, self.db, app=self)
        except Exception as e:
            print(f"[ERROR] show_view: failed to create view '{view_name}': {e}")
            traceback.print_exc()

    def toggle_theme(self):
        self.current_theme = 'dark' if self.current_theme == 'light' else 'light'
        self.theme = Theme.get_theme(self.current_theme)
        messagebox.showinfo("Tema", "El cambio de tema completo estará disponible en la próxima versión.\nActualmente soporta cambios parciales.")

    def logout(self):
        if messagebox.askyesno("Cerrar Sesión", "¿Deseas cerrar sesión?"):
            self.auth_controller.logout()
            self.show_login()

    def on_closing(self):
        if messagebox.askokcancel("Salir", "¿Deseas salir de APUTS Manager?"):
            self.root.destroy()

def main():
    root = tk.Tk()
    app = AputsManagerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()