#!/usr/bin/env python3
"""
Script de diagnóstico para el analizador de videos
"""
import os
import sys
import django
from pathlib import Path

# Configurar Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'video_analyzer.settings')
django.setup()

from django.conf import settings
from analyzer.models import Video, Subtitle, ChatSession
from analyzer.llm_agent import VideoAnalysisAgent
from analyzer.embeddings import embedding_service
import logging

# Configurar logging
logging.basicConfig(level=logging.DEBUG, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def check_environment():
    """Verifica la configuración del entorno"""
    print("🔍 Verificando configuración del entorno...")
    
    # Verificar variables de entorno
    openai_key = settings.OPENAI_API_KEY
    if not openai_key or openai_key == 'your_openai_api_key_here':
        print("❌ OPENAI_API_KEY no configurado correctamente")
        return False
    else:
        print(f"✅ OPENAI_API_KEY configurado: {openai_key[:10]}...")
    
    # Verificar archivo .env
    env_file = Path('.env')
    if env_file.exists():
        print("✅ Archivo .env encontrado")
    else:
        print("⚠️  Archivo .env no encontrado")
    
    return True

def check_database():
    """Verifica la base de datos"""
    print("\n🔍 Verificando base de datos...")
    
    try:
        # Verificar videos
        video_count = Video.objects.count()
        print(f"✅ Videos en BD: {video_count}")
        
        if video_count > 0:
            video = Video.objects.first()
            print(f"   - Primer video: {video.video_id} - {video.title}")
            
            # Verificar subtítulos
            subtitle_count = video.subtitles.count()
            print(f"   - Subtítulos: {subtitle_count}")
            
            if subtitle_count > 0:
                # Verificar embeddings
                embedding_count = video.subtitles.filter(embedding__isnull=False).count()
                print(f"   - Embeddings: {embedding_count}")
            else:
                print("❌ No hay subtítulos para el video")
                return False
        else:
            print("❌ No hay videos en la base de datos")
            return False
            
    except Exception as e:
        print(f"❌ Error verificando base de datos: {e}")
        return False
    
    return True

def check_llm_agent():
    """Verifica el agente LLM"""
    print("\n🔍 Verificando agente LLM...")
    
    try:
        agent = VideoAnalysisAgent()
        print("✅ Agente LLM inicializado correctamente")
        
        # Probar con datos de prueba
        test_subtitles = [
            {'text': 'Hola mundo', 'start_time': 0.0, 'duration': 2.0},
            {'text': 'Este es un video de prueba', 'start_time': 2.0, 'duration': 3.0}
        ]
        
        print("🧪 Probando análisis con datos de prueba...")
        result = agent.analyze_video_content('test', test_subtitles, '¿De qué trata este video?')
        
        if result.get('type') == 'error':
            print(f"❌ Error en agente LLM: {result.get('error')}")
            return False
        else:
            print("✅ Agente LLM funcionando correctamente")
            print(f"   - Respuesta: {result.get('answer', 'N/A')[:100]}...")
            
    except Exception as e:
        print(f"❌ Error inicializando agente LLM: {e}")
        return False
    
    return True

def check_embeddings():
    """Verifica el servicio de embeddings"""
    print("\n🔍 Verificando servicio de embeddings...")
    
    try:
        # Verificar que el servicio esté inicializado
        print(f"✅ Servicio de embeddings inicializado")
        print(f"   - Modelo: {embedding_service.model_name}")
        print(f"   - Dimensión: {embedding_service.dimension}")
        
        # Verificar índice FAISS
        if embedding_service.index:
            print(f"   - Índice FAISS: {embedding_service.index.ntotal} vectores")
        else:
            print("❌ Índice FAISS no inicializado")
            return False
        
        # Probar búsqueda
        print("🧪 Probando búsqueda semántica...")
        results = embedding_service.search_similar('exorcismo', k=3)
        
        if results:
            print(f"✅ Búsqueda semántica funcionando: {len(results)} resultados")
            for i, (subtitle_id, score) in enumerate(results[:3], 1):
                print(f"   {i}. ID: {subtitle_id}, Score: {score:.3f}")
        else:
            print("⚠️  No se encontraron resultados en búsqueda semántica")
            
    except Exception as e:
        print(f"❌ Error en servicio de embeddings: {e}")
        return False
    
    return True

def test_chat_flow():
    """Prueba el flujo completo de chat"""
    print("\n🔍 Probando flujo completo de chat...")
    
    try:
        # Obtener un video
        video = Video.objects.first()
        if not video:
            print("❌ No hay videos para probar")
            return False
        
        print(f"📹 Probando con video: {video.video_id}")
        
        # Crear sesión de chat
        from analyzer.models import ChatSession
        session = ChatSession.objects.create(
            video=video,
            session_id='test-session-123'
        )
        print(f"✅ Sesión de chat creada: {session.session_id}")
        
        # Simular envío de mensaje
        from analyzer.llm_agent import video_agent
        
        subtitles = list(video.subtitles.all()[:10])  # Solo primeros 10 para prueba
        subtitles_data = [
            {
                'text': sub.text,
                'start_time': sub.start_time,
                'duration': sub.duration
            }
            for sub in subtitles
        ]
        
        print("💬 Enviando mensaje de prueba...")
        result = video_agent.analyze_video_content(
            video.video_id,
            subtitles_data,
            "¿De qué trata este video?"
        )
        
        if result.get('type') == 'error':
            print(f"❌ Error en chat: {result.get('error')}")
            return False
        else:
            print("✅ Chat funcionando correctamente")
            print(f"   - Respuesta: {result.get('answer', 'N/A')[:200]}...")
        
        # Limpiar sesión de prueba
        session.delete()
        print("🧹 Sesión de prueba eliminada")
        
    except Exception as e:
        print(f"❌ Error en flujo de chat: {e}")
        return False
    
    return True

def main():
    """Función principal de diagnóstico"""
    print("🔧 Diagnóstico del Analizador de Videos")
    print("=" * 50)
    
    checks = [
        ("Configuración del entorno", check_environment),
        ("Base de datos", check_database),
        ("Agente LLM", check_llm_agent),
        ("Servicio de embeddings", check_embeddings),
        ("Flujo de chat", test_chat_flow),
    ]
    
    results = []
    
    for name, check_func in checks:
        print(f"\n{'='*20} {name} {'='*20}")
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ Error inesperado en {name}: {e}")
            results.append((name, False))
    
    # Resumen
    print(f"\n{'='*50}")
    print("📊 RESUMEN DEL DIAGNÓSTICO")
    print("=" * 50)
    
    passed = 0
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Resultado: {passed}/{len(results)} checks pasaron")
    
    if passed == len(results):
        print("🎉 ¡Todo está funcionando correctamente!")
    else:
        print("⚠️  Algunos componentes necesitan atención")
        print("\n💡 Sugerencias:")
        if not results[0][1]:  # Environment
            print("   - Configura tu OpenAI API Key en el archivo .env")
        if not results[1][1]:  # Database
            print("   - Ejecuta: python manage.py import_subtitles --generate-embeddings")
        if not results[2][1]:  # LLM Agent
            print("   - Verifica tu conexión a internet y API Key de OpenAI")
        if not results[3][1]:  # Embeddings
            print("   - Reconstruye el índice: python manage.py shell -c 'from analyzer.embeddings import embedding_service; embedding_service.rebuild_index([])'")

if __name__ == "__main__":
    main()