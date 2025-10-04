#!/usr/bin/env python3
"""
Script de verificación final para confirmar que el chat funciona
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_frontend_access():
    """Prueba acceso al frontend"""
    print("🌐 Probando acceso al frontend...")
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ Frontend accesible")
            return True
        else:
            print(f"❌ Frontend no accesible: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error accediendo al frontend: {e}")
        return False

def test_api_endpoints():
    """Prueba endpoints de la API"""
    print("\n🔌 Probando endpoints de la API...")
    
    # Probar listado de videos
    try:
        response = requests.get(f"{BASE_URL}/api/videos/")
        if response.status_code == 200:
            videos = response.json()
            print(f"✅ API de videos: {len(videos)} videos encontrados")
        else:
            print(f"❌ API de videos: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error en API de videos: {e}")
        return False
    
    return True

def test_chat_workflow():
    """Prueba el flujo completo de chat"""
    print("\n💬 Probando flujo completo de chat...")
    
    try:
        # 1. Iniciar sesión
        print("  1️⃣ Iniciando sesión...")
        session_response = requests.post(f"{BASE_URL}/api/chat/start_session/", json={
            "video_id": "NkNrSJvxdqk"
        })
        
        if session_response.status_code != 200:
            print(f"   ❌ Error iniciando sesión: {session_response.status_code}")
            return False
        
        session_data = session_response.json()
        session_id = session_data['id']
        print(f"   ✅ Sesión iniciada: {session_data['session_id']}")
        
        # 2. Enviar mensaje
        print("  2️⃣ Enviando mensaje...")
        message_response = requests.post(f"{BASE_URL}/api/chat/{session_id}/send_message/", json={
            "message": "¿De qué trata este video?"
        })
        
        if message_response.status_code != 200:
            print(f"   ❌ Error enviando mensaje: {message_response.status_code}")
            print(f"   Respuesta: {message_response.text}")
            return False
        
        data = message_response.json()
        print(f"   ✅ Mensaje enviado exitosamente")
        print(f"   📝 Usuario: {data['user_message']['content']}")
        print(f"   🤖 Asistente: {data['assistant_message']['content'][:100]}...")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error en flujo de chat: {e}")
        return False

def test_semantic_search():
    """Prueba búsqueda semántica"""
    print("\n🔍 Probando búsqueda semántica...")
    
    try:
        # Obtener ID del video
        videos_response = requests.get(f"{BASE_URL}/api/videos/")
        videos = videos_response.json()
        video_id = videos[0]['id']
        
        # Realizar búsqueda
        search_response = requests.post(f"{BASE_URL}/api/videos/{video_id}/semantic_search/", json={
            "query": "exorcismos",
            "k": 3
        })
        
        if search_response.status_code == 200:
            results = search_response.json()
            print(f"   ✅ Búsqueda exitosa: {results['total_found']} resultados")
            for i, result in enumerate(results['results'][:2], 1):
                subtitle = result['subtitle']
                score = result['similarity_score']
                print(f"   {i}. [{subtitle['start_time']:.1f}s] {subtitle['text'][:50]}... (Score: {score:.3f})")
            return True
        else:
            print(f"   ❌ Error en búsqueda: {search_response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error en búsqueda semántica: {e}")
        return False

def main():
    """Función principal de verificación"""
    print("🔧 Verificación Final del Analizador de Videos")
    print("=" * 60)
    
    tests = [
        ("Frontend", test_frontend_access),
        ("API Endpoints", test_api_endpoints),
        ("Chat Workflow", test_chat_workflow),
        ("Búsqueda Semántica", test_semantic_search),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Error inesperado en {test_name}: {e}")
            results.append((test_name, False))
    
    # Resumen final
    print(f"\n{'='*60}")
    print("📊 RESUMEN DE VERIFICACIÓN")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Resultado: {passed}/{len(results)} pruebas pasaron")
    
    if passed == len(results):
        print("\n🎉 ¡TODAS LAS PRUEBAS PASARON!")
        print("✅ El analizador de videos está funcionando correctamente")
        print("🌐 Accede a http://localhost:8000 para usar la aplicación")
        print("\n💡 Funcionalidades disponibles:")
        print("   - Chat inteligente con análisis de video")
        print("   - Búsqueda semántica de subtítulos")
        print("   - Generación de resúmenes")
        print("   - Identificación de patrones")
        print("   - API REST completa")
    else:
        print(f"\n⚠️  {len(results) - passed} pruebas fallaron")
        print("🔍 Revisa los logs con: python monitor_logs.py")
        print("🔧 Ejecuta diagnóstico: python diagnose_analyzer.py")

if __name__ == "__main__":
    main()