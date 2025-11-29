#!/usr/bin/env python3
"""
Script de pruebas para APUTS Manager
Ejecuta pruebas de todos los componentes principales
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_database():
    print("\n[1/7] Probando Base de Datos...")
    try:
        from database.database import Database
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM usuarios")
        row = cursor.fetchone()
        usuarios = row['count'] if row and row['count'] is not None else 0
        cursor.execute("SELECT COUNT(*) as count FROM lugares")
        row = cursor.fetchone()
        lugares = row['count'] if row and row['count'] is not None else 0
        db.close()
        print(f"  ✓ Base de datos creada")
        print(f"  ✓ Usuarios registrados: {usuarios}")
        print(f"  ✓ Lugares disponibles: {lugares}")
        assert usuarios >= 0
        assert lugares >= 0
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def test_models():
    print("\n[2/7] Probando Modelos...")
    try:
        from models.usuario import Usuario
        from models.lugar import Lugar
        from models.aput import Aput

        usuario = Usuario(nombre="Test", apellido="Usuario")
        lugar = Lugar(nombre="Test Lugar", aputs_otorgados=5)
        aput = Aput(cantidad=10)

        print(f"  ✓ Usuario: {usuario.get_nombre_completo()}")
        print(f"  ✓ Lugar: {lugar.nombre}")
        print(f"  ✓ APUT: {aput.cantidad}")
        assert usuario.get_nombre_completo() == "Test Usuario"
        assert lugar.nombre == "Test Lugar"
        assert aput.cantidad == 10
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def test_auth():
    print("\n[3/7] Probando Autenticación...")
    try:
        from database.database import Database
        from controllers.auth_controller import AuthController

        db = Database()
        auth = AuthController(db)

        success, user = auth.login('admin@uts.edu', 'admin123')
        assert success is True
        assert isinstance(user, object)
        print(f"  ✓ Login exitoso: {user.get_nombre_completo()}")
        print(f"  ✓ Rol: {user.rol}")
        auth.logout()
        print(f"  ✓ Logout exitoso")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def test_lugares():
    print("\n[4/7] Probando Gestión de Lugares...")
    try:
        from database.database import Database
        from controllers.lugar_controller import LugarController

        db = Database()
        lugar_ctrl = LugarController(db)

        lugares = lugar_ctrl.obtener_lugares()
        tipos = lugar_ctrl.obtener_tipos_lugar()

        print(f"  ✓ Lugares encontrados: {len(lugares)}")
        print(f"  ✓ Tipos de lugares: {', '.join(tipos)}")
        assert isinstance(lugares, list)
        assert isinstance(tipos, list)
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def test_aputs():
    print("\n[5/7] Probando Gestión de APUTS...")
    try:
        from database.database import Database
        from controllers.auth_controller import AuthController
        from controllers.aput_controller import AputController

        db = Database()
        auth = AuthController(db)
        aput_ctrl = AputController(db)

        success, user = auth.login('admin@uts.edu', 'admin123')
        assert success is True

        stats = aput_ctrl.obtener_estadisticas(user.id)
        aputs = aput_ctrl.obtener_aputs_usuario(user.id)

        print(f"  ✓ Estadísticas obtenidas")
        print(f"  ✓ Total APUTS: {stats['total']}")
        print(f"  ✓ Meta: {stats['meta']}")
        print(f"  ✓ Registros: {len(aputs)}")
        assert isinstance(stats, dict)
        assert 'total' in stats
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def test_reports():
    print("\n[6/7] Probando Generación de Reportes...")
    try:
        from reports.report_generator import ReportGenerator

        report_gen = ReportGenerator()
        print(f"  ✓ Generador de reportes creado")

        datos = [{'Campo1': 'Valor1', 'Campo2': 'Valor2'}]
        success, msg = report_gen.generar_reporte_csv(datos, '/tmp/test_report.csv')
        assert success is True
        print(f"  ✓ CSV generado correctamente: {msg}")

        try:
            from reportlab.lib.pagesizes import letter
            print(f"  ✓ ReportLab disponible para PDFs")
        except Exception:
            print(f"  ⚠ ReportLab no instalado (pip install reportlab)")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def test_theme():
    print("\n[7/7] Probando Sistema de Temas...")
    try:
        from utils.theme import Theme

        light = Theme.get_theme('light')
        dark = Theme.get_theme('dark')

        print(f"  ✓ Tema claro: {len(light)} colores")
        print(f"  ✓ Tema oscuro: {len(dark)} colores")
        assert isinstance(light, dict)
        assert isinstance(dark, dict)
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def main():
    print("=" * 70)
    print(" APUTS Manager - Suite de Pruebas")
    print("=" * 70)

    tests = [
        test_database,
        test_models,
        test_auth,
        test_lugares,
        test_aputs,
        test_reports,
        test_theme
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"  ✗ Error inesperado: {e}")
            failed += 1

    print("\n" + "=" * 70)
    print(f" Resultados: {passed} pruebas exitosas, {failed} pruebas fallidas")
    print("=" * 70)

    if failed == 0:
        print("\n✓ Todas las pruebas pasaron exitosamente!")
        print("\nLa aplicación está lista para usar.")
        print("Ejecuta: python3 run.py")
    else:
        print(f"\n✗ {failed} prueba(s) fallaron.")
        print("Revisa los errores arriba.")

    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
