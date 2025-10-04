#!/usr/bin/env python3
"""
Script de inicio rápido para el Analizador de Videos
"""
import os
import sys
import subprocess
import time
from pathlib import Path

def check_requirements():
    """Verifica que los requisitos estén instalados"""
    print("🔍 Verificando requisitos...")
    
    try:
        import django
        import sentence_transformers
        import openai
        import torch
        import faiss
        print("✅ Todas las dependencias están instaladas")
        return True
    except ImportError as e:
        print(f"❌ Dependencia faltante: {e}")
        print("💡 Ejecuta: pip install -r requirements.txt")
        return False

def check_env_file():
    """Verifica que el archivo .env esté configurado"""
    print("🔍 Verificando configuración...")
    
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ Archivo .env no encontrado")
        print("💡 Copia .env.example a .env y configura tu OpenAI API Key")
        return False
    
    with open(env_file) as f:
        content = f.read()
        if "your_openai_api_key_here" in content:
            print("⚠️  OpenAI API Key no configurado en .env")
            print("💡 Edita .env y agrega tu API Key real")
            return False
    
    print("✅ Configuración verificada")
    return True

def check_database():
    """Verifica que la base de datos esté configurada"""
    print("🔍 Verificando base de datos...")
    
    try:
        subprocess.run([sys.executable, "manage.py", "migrate", "--check"], 
                      check=True, capture_output=True)
        print("✅ Base de datos configurada")
        return True
    except subprocess.CalledProcessError:
        print("⚠️  Ejecutando migraciones...")
        try:
            subprocess.run([sys.executable, "manage.py", "migrate"], check=True)
            print("✅ Migraciones completadas")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Error en migraciones: {e}")
            return False

def check_data():
    """Verifica que haya datos importados"""
    print("🔍 Verificando datos...")
    
    try:
        result = subprocess.run([sys.executable, "manage.py", "shell", "-c", 
                               "from analyzer.models import Video; print(Video.objects.count())"], 
                              capture_output=True, text=True)
        
        video_count = int(result.stdout.strip())
        if video_count > 0:
            print(f"✅ {video_count} videos encontrados")
            return True
        else:
            print("⚠️  No hay videos importados")
            print("💡 Ejecuta: python manage.py import_subtitles --generate-embeddings")
            return False
    except Exception as e:
        print(f"❌ Error verificando datos: {e}")
        return False

def start_server():
    """Inicia el servidor Django"""
    print("🚀 Iniciando servidor...")
    print("🌐 Accede a http://localhost:8000")
    print("⏹️  Presiona Ctrl+C para detener")
    print("-" * 50)
    
    try:
        subprocess.run([sys.executable, "manage.py", "runserver"])
    except KeyboardInterrupt:
        print("\n👋 Servidor detenido")

def main():
    """Función principal"""
    print("🎬 Analizador de Videos - Inicio Rápido")
    print("=" * 50)
    
    # Verificar requisitos
    if not check_requirements():
        return
    
    # Verificar configuración
    if not check_env_file():
        return
    
    # Verificar base de datos
    if not check_database():
        return
    
    # Verificar datos
    if not check_data():
        print("\n💡 Para importar datos:")
        print("   python manage.py import_subtitles --generate-embeddings")
        return
    
    print("\n✅ Todo listo!")
    print("🎯 Características disponibles:")
    print("   - Búsqueda semántica de subtítulos")
    print("   - Chat inteligente con análisis")
    print("   - Generación de resúmenes")
    print("   - Identificación de patrones")
    print("   - API REST completa")
    
    # Preguntar si iniciar servidor
    response = input("\n¿Iniciar servidor ahora? (y/n): ").lower().strip()
    if response in ['y', 'yes', 'sí', 's']:
        start_server()
    else:
        print("👋 Para iniciar manualmente: python manage.py runserver")

if __name__ == "__main__":
    main()