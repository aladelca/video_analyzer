#!/usr/bin/env python3
"""
Script de prueba para el analizador de videos
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000/api"

def test_video_info():
    """Prueba obtener información del video"""
    print("🎬 Probando información del video...")
    response = requests.get(f"{BASE_URL}/videos/")
    if response.status_code == 200:
        videos = response.json()
        print(f"✅ Videos encontrados: {len(videos)}")
        for video in videos:
            print(f"   - {video['video_id']}: {video['title']} ({video['subtitle_count']} subtítulos)")
        return videos[0] if videos else None
    else:
        print(f"❌ Error obteniendo videos: {response.status_code}")
        return None

def test_semantic_search(video_id):
    """Prueba búsqueda semántica"""
    print("\n🔍 Probando búsqueda semántica...")
    query = "exorcismos y posesiones"
    data = {"query": query, "k": 5}
    
    response = requests.post(f"{BASE_URL}/videos/{video_id}/semantic_search/", json=data)
    if response.status_code == 200:
        results = response.json()
        print(f"✅ Búsqueda exitosa: {results['total_found']} resultados")
        for i, result in enumerate(results['results'][:3], 1):
            subtitle = result['subtitle']
            score = result['similarity_score']
            print(f"   {i}. [{subtitle['start_time']:.1f}s] {subtitle['text'][:60]}... (Score: {score:.3f})")
        return True
    else:
        print(f"❌ Error en búsqueda: {response.status_code}")
        return False

def test_chat_session(video_id):
    """Prueba sesión de chat"""
    print("\n💬 Probando sesión de chat...")
    
    # Iniciar sesión
    session_data = {"video_id": video_id}
    response = requests.post(f"{BASE_URL}/chat/start_session/", json=session_data)
    
    if response.status_code != 200:
        print(f"❌ Error iniciando sesión: {response.status_code}")
        return False
    
    session = response.json()
    session_id = session['session_id']
    print(f"✅ Sesión iniciada: {session_id}")
    
    # Enviar mensaje
    message_data = {"message": "¿De qué trata este video?"}
    response = requests.post(f"{BASE_URL}/chat/{session_id}/send_message/", json=message_data)
    
    if response.status_code == 200:
        chat_response = response.json()
        print(f"✅ Respuesta del chat:")
        print(f"   Usuario: {chat_response['user_message']['content']}")
        print(f"   Asistente: {chat_response['assistant_message']['content'][:200]}...")
        return True
    else:
        print(f"❌ Error en chat: {response.status_code}")
        return False

def test_analysis(video_id):
    """Prueba análisis del video"""
    print("\n📊 Probando análisis del video...")
    
    analysis_types = [
        {"analysis_type": "general"},
        {"analysis_type": "summary", "summary_type": "brief"},
        {"analysis_type": "patterns", "pattern_type": "general"}
    ]
    
    for analysis in analysis_types:
        print(f"   Probando: {analysis['analysis_type']}")
        response = requests.post(f"{BASE_URL}/analysis/{video_id}/", json=analysis)
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ {analysis['analysis_type']} completado")
        else:
            print(f"   ❌ Error en {analysis['analysis_type']}: {response.status_code}")

def main():
    """Función principal de prueba"""
    print("🚀 Iniciando pruebas del Analizador de Videos")
    print("=" * 50)
    
    # Esperar un momento para que el servidor esté listo
    time.sleep(2)
    
    # Probar información del video
    video = test_video_info()
    if not video:
        print("❌ No se pudo obtener información del video")
        return
    
    video_id = video['id']
    video_video_id = video['video_id']
    
    # Probar búsqueda semántica
    test_semantic_search(video_id)
    
    # Probar chat
    test_chat_session(video_video_id)
    
    # Probar análisis
    test_analysis(video_video_id)
    
    print("\n" + "=" * 50)
    print("✅ Pruebas completadas!")
    print(f"🌐 Accede a http://localhost:8000 para usar la interfaz web")

if __name__ == "__main__":
    main()