#!/usr/bin/env python3
"""
Script de prueba específico para el chat
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000/api"

def test_chat_flow():
    """Prueba el flujo completo de chat"""
    print("🧪 Probando flujo completo de chat...")
    
    # 1. Iniciar sesión
    print("1️⃣ Iniciando sesión de chat...")
    session_response = requests.post(f"{BASE_URL}/chat/start_session/", json={
        "video_id": "NkNrSJvxdqk"
    })
    
    if session_response.status_code != 200:
        print(f"❌ Error iniciando sesión: {session_response.status_code}")
        print(f"   Respuesta: {session_response.text}")
        return False
    
    session_data = session_response.json()
    session_id = session_data['id']  # Usar el ID de la base de datos
    session_uuid = session_data['session_id']  # UUID para referencia
    print(f"✅ Sesión iniciada: {session_uuid} (ID: {session_id})")
    
    # 2. Enviar mensaje
    print("2️⃣ Enviando mensaje...")
    message_response = requests.post(f"{BASE_URL}/chat/{session_id}/send_message/", json={
        "message": "¿De qué trata este video?"
    })
    
    print(f"   Status Code: {message_response.status_code}")
    print(f"   Headers: {dict(message_response.headers)}")
    
    if message_response.status_code == 200:
        data = message_response.json()
        print("✅ Mensaje enviado exitosamente")
        print(f"   Usuario: {data['user_message']['content']}")
        print(f"   Asistente: {data['assistant_message']['content'][:200]}...")
        print(f"   Análisis: {data['analysis']['type']}")
        return True
    else:
        print(f"❌ Error enviando mensaje: {message_response.status_code}")
        print(f"   Respuesta: {message_response.text}")
        return False

def test_direct_llm():
    """Prueba directa del agente LLM"""
    print("\n🧪 Probando agente LLM directamente...")
    
    try:
        import os
        import sys
        import django
        from pathlib import Path
        
        # Configurar Django
        sys.path.append('.')
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'video_analyzer.settings')
        django.setup()
        
        from analyzer.models import Video
        from analyzer.llm_agent import VideoAnalysisAgent
        
        # Obtener video
        video = Video.objects.get(video_id="NkNrSJvxdqk")
        subtitles = list(video.subtitles.all()[:10])
        
        subtitles_data = [
            {
                'text': sub.text,
                'start_time': sub.start_time,
                'duration': sub.duration
            }
            for sub in subtitles
        ]
        
        # Probar agente
        agent = VideoAnalysisAgent()
        result = agent.analyze_video_content(
            video.video_id,
            subtitles_data,
            "¿De qué trata este video?"
        )
        
        print(f"✅ Agente LLM funcionando")
        print(f"   Tipo: {result.get('type')}")
        print(f"   Respuesta: {result.get('answer', 'N/A')[:200]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en agente LLM: {e}")
        return False

def main():
    """Función principal"""
    print("🔧 Prueba Específica del Chat")
    print("=" * 40)
    
    # Probar agente LLM directamente
    if not test_direct_llm():
        print("❌ El agente LLM no funciona correctamente")
        return
    
    # Probar flujo de chat completo
    if not test_chat_flow():
        print("❌ El flujo de chat no funciona correctamente")
        return
    
    print("\n✅ ¡Todas las pruebas pasaron!")

if __name__ == "__main__":
    main()