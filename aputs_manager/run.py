#!/usr/bin/env python3
"""
Script de inicio para APUTS Manager
Ejecuta este archivo para iniciar la aplicación
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import tkinter as tk
    from main import main

    print("=" * 60)
    print("APUTS Manager - Sistema de Gestión de APUTS UTS")
    print("=" * 60)
    print("\nIniciando aplicación...")
    print("\nUsuario administrador por defecto:")
    print("  Correo: admin@uts.edu")
    print("  Contraseña: admin123")
    print("\nTambién puedes crear una nueva cuenta de estudiante.")
    print("-" * 60)

    main()

except ImportError as e:
    print(f"\n❌ Error de importación: {e}")
    print("\nAsegúrate de tener Python 3.7+ instalado con tkinter.")
    print("En Ubuntu/Debian: sudo apt-get install python3-tk")
    print("En Fedora: sudo dnf install python3-tkinter")
    sys.exit(1)

except Exception as e:
    print(f"\n❌ Error al iniciar la aplicación: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
