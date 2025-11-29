import tkinter as tk
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from aputs_manager.main import AputsManagerApp

root = tk.Tk()
root.withdraw()
app = AputsManagerApp(root)

# Ensure admin logged in
if not app.auth_controller.get_current_user():
    success, user = app.auth_controller.login('admin@uts.edu','admin123')

app.show_main_app()

views = ['dashboard','aputs','lugares','estadisticas','historial','notificaciones','perfil']

for v in views:
    print(f"\n=== View: {v} ===")
    app.show_view(v)
    cv = app.current_view
    if not cv:
        print('current_view is None')
        continue
    main_frame = getattr(cv, 'main_frame', None)
    if main_frame is None:
        print('No main_frame attribute')
        continue
    children = main_frame.winfo_children()
    print(f"main_frame children count: {len(children)}")
    for i, c in enumerate(children[:10]):
        print(f" child {i}: type={type(c).__name__}, str={str(c)}")
        # Deep inspect: show descendant Labels/Buttons with text
        def inspect_widget(w, depth=0, limit=20):
            info = ''
            prefix = '  ' * depth
            t = type(w).__name__
            try:
                text = ''
                if hasattr(w, 'cget'):
                    try:
                        text = w.cget('text')
                    except Exception:
                        text = ''
                info = f"{prefix}{t}: text='{text}' bg='{w.cget('bg') if hasattr(w,'cget') else ''}' fg='{w.cget('fg') if hasattr(w,'cget') else ''}'"
            except Exception:
                info = f"{prefix}{t}"
            print(info)
            if depth < 3:
                for child in w.winfo_children()[:limit]:
                    inspect_widget(child, depth+1, limit)

        print('\nDeep inspect of main_frame:')
        inspect_widget(main_frame, 0, 50)

print('\nWidget hierarchy for main_container:')
mc = app.main_container
print(f"main_container children: {len(mc.winfo_children())}")
for i,c in enumerate(mc.winfo_children()):
    print(i, type(c).__name__)

root.destroy()
print('\nDone')
