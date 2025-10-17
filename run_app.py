#!/usr/bin/env python3
"""
Script principal para ejecutar la aplicación de Teoría de Colas
"""
import sys
import os

# Añadir src al path de Python
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
sys.path.insert(0, src_dir)

print(f"📁 Buscando en: {src_dir}")
print(f"📄 Archivos en src: {[f for f in os.listdir(src_dir) if os.path.isfile(os.path.join(src_dir, f))]}")

try:
    from queue_analyzer import create_queue_analysis_app
    print("✅ Módulo importado correctamente")
except ImportError as e:
    print(f"❌ Error de importación: {e}")
    print("🔍 Path de Python actual:")
    for path in sys.path:
        print(f"   - {path}")
    sys.exit(1)

if __name__ == "__main__":
    print("🚀 Iniciando Analizador Avanzado de Teoría de Colas...")
    app = create_queue_analysis_app()
    app.launch(server_name="127.0.0.1", server_port=7860)