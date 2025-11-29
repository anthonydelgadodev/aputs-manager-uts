# Guía de Instalación - APUTS Manager

## Requisitos Previos

### 1. Python 3.7 o superior
Verifica que tengas Python instalado:
```bash
python3 --version
```

Si no está instalado:
- **Ubuntu/Debian**: `sudo apt install python3 python3-pip python3-tk`
- **Fedora**: `sudo dnf install python3 python3-pip python3-tkinter`
- **macOS**: `brew install python-tk`
- **Windows**: Descarga desde [python.org](https://www.python.org/downloads/)

## Instalación Rápida

### Opción 1: Instalación Completa (con reportes PDF)
```bash
cd aputs_manager
pip install -r requirements.txt
python3 test_app.py
python3 run.py
```

### Opción 2: Instalación Básica (sin reportes PDF)
```bash
cd aputs_manager
python3 test_app.py
python3 run.py
```

## Verificación de Instalación

Ejecuta el script de pruebas:
```bash
python3 test_app.py
```

Si todas las pruebas pasan, la aplicación está lista.

## Iniciar la Aplicación

```bash
python3 run.py
```

O directamente:
```bash
python3 main.py
```

## Credenciales por Defecto

**Usuario Administrador:**
- Correo: `admin@uts.edu`
- Contraseña: `admin123`

También puedes crear una cuenta de estudiante desde el registro.

## Solución de Problemas

### Error: "No module named 'tkinter'"
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# Fedora
sudo dnf install python3-tkinter

# macOS
brew install python-tk
```

### Error: "No module named 'reportlab'"
Esto es opcional. Para habilitar reportes PDF:
```bash
pip install reportlab
```

### La base de datos no se crea
Verifica que tengas permisos de escritura en el directorio de la aplicación.

### Ventanas no se muestran correctamente
Asegúrate de tener un entorno gráfico disponible. La aplicación requiere GUI.

## Desinstalación

Simplemente elimina el directorio `aputs_manager`:
```bash
rm -rf aputs_manager
```

La base de datos se encuentra en `aputs_manager/database/aputs_manager.db`

## Actualización

Para actualizar la aplicación:
1. Haz backup de tu base de datos (desde la aplicación: Perfil → Crear Backup)
2. Reemplaza los archivos
3. Restaura el backup si es necesario

## Soporte

Para problemas o preguntas, contacta al equipo de desarrollo de la UTS.
