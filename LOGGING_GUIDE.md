# 📊 Guía de Logging - Analizador de Videos

## 🔍 Sistema de Logging Implementado

Se ha implementado un sistema de logging comprehensivo para diagnosticar y monitorear el funcionamiento del analizador de videos.

### 📁 Archivos de Log

- **Archivo principal**: `logs/analyzer.log`
- **Niveles**: DEBUG, INFO, WARNING, ERROR
- **Formato**: Timestamp + Módulo + Proceso + Hilo + Mensaje

### 🎯 Componentes con Logging

#### 1. **Vistas de Chat** (`analyzer/views.py`)
- ✅ Inicio de sesión de chat
- ✅ Envío de mensajes
- ✅ Validación de datos
- ✅ Errores de base de datos
- ✅ Respuestas del agente LLM

#### 2. **Agente LLM** (`analyzer/llm_agent.py`)
- ✅ Inicialización del cliente OpenAI
- ✅ Procesamiento de consultas
- ✅ Comunicación con API de OpenAI
- ✅ Manejo de errores de API

#### 3. **Servicio de Embeddings** (`analyzer/embeddings.py`)
- ✅ Carga de índices FAISS
- ✅ Generación de embeddings
- ✅ Búsquedas semánticas

### 🚀 Herramientas de Monitoreo

#### 1. **Script de Diagnóstico**
```bash
python diagnose_analyzer.py
```
- Verifica configuración del entorno
- Prueba base de datos
- Valida agente LLM
- Comprueba servicio de embeddings
- Prueba flujo completo de chat

#### 2. **Script de Prueba de Chat**
```bash
python test_chat.py
```
- Prueba agente LLM directamente
- Prueba flujo completo de chat via API
- Identifica problemas específicos

#### 3. **Monitor de Logs en Tiempo Real**
```bash
python monitor_logs.py
```
- Monitorea logs en tiempo real
- Colorea mensajes por nivel
- Útil para debugging en vivo

### 🔧 Configuración de Logging

#### En `settings.py`:
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'DEBUG',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'logs' / 'analyzer.log',
            'formatter': 'verbose',
        },
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'loggers': {
        'analyzer': {
            'handlers': ['file', 'console'],
            'level': 'DEBUG',
            'propagate': True,
        },
    },
}
```

### 📋 Tipos de Logs

#### 🟢 **INFO** - Operaciones normales
- `🚀 Iniciando nueva sesión de chat...`
- `✅ Sesión creada exitosamente`
- `📨 Nuevo mensaje recibido`
- `🤖 Enviando consulta al agente LLM...`

#### 🔵 **DEBUG** - Información detallada
- `📝 Prompt del sistema preparado: 1062 caracteres`
- `📄 Respuesta completa: El video trata sobre...`
- `🔍 Contenido de respuesta: {...}`

#### 🟡 **WARNING** - Advertencias
- `⚠️ No hay subtítulos para este video`
- `⚠️ Archivo .env no encontrado`

#### 🔴 **ERROR** - Errores críticos
- `❌ Error obteniendo sesión: ...`
- `❌ Error en agente LLM: ...`
- `❌ Error en OpenAI API: ...`

### 🐛 Problemas Identificados y Solucionados

#### 1. **Problema**: "No se puede procesar tu mensaje"
- **Causa**: Frontend usaba `session_id` (UUID) en lugar de `id` (DB ID)
- **Solución**: Actualizado frontend para usar `session.id`
- **Log**: `❌ Error obteniendo sesión {pk}: ...`

#### 2. **Problema**: Error 404 "Sesión no encontrada"
- **Causa**: URL incorrecta en API calls
- **Solución**: Corregido mapeo de IDs en frontend
- **Log**: `✅ Sesión encontrada: {session.session_id} para video {session.video.video_id}`

#### 3. **Problema**: Errores de OpenAI API
- **Causa**: API Key no configurado o inválido
- **Solución**: Validación de configuración
- **Log**: `❌ OPENAI_API_KEY no configurado en settings`

### 📊 Métricas de Logging

#### Logs por Componente:
- **Chat Views**: ~15 tipos de logs
- **LLM Agent**: ~10 tipos de logs
- **Embeddings**: ~8 tipos de logs
- **Diagnóstico**: ~20 checks

#### Frecuencia Típica:
- **Por mensaje de chat**: 8-12 logs
- **Por análisis**: 5-8 logs
- **Por búsqueda**: 3-5 logs

### 🔍 Cómo Usar los Logs

#### 1. **Para Debugging**
```bash
# Monitorear en tiempo real
python monitor_logs.py

# Ver logs recientes
tail -f logs/analyzer.log

# Buscar errores específicos
grep "ERROR" logs/analyzer.log
```

#### 2. **Para Análisis**
```bash
# Contar tipos de logs
grep -c "INFO" logs/analyzer.log
grep -c "ERROR" logs/analyzer.log

# Ver logs de un componente específico
grep "ChatViewSet" logs/analyzer.log
```

#### 3. **Para Monitoreo**
```bash
# Verificar salud del sistema
python diagnose_analyzer.py

# Probar funcionalidad específica
python test_chat.py
```

### 🎯 Mejores Prácticas

1. **Siempre revisar logs** antes de reportar problemas
2. **Usar el diagnóstico** para verificar configuración
3. **Monitorear en tiempo real** durante desarrollo
4. **Limpiar logs** periódicamente para evitar archivos grandes
5. **Documentar errores** encontrados para futuras referencias

### 📈 Próximas Mejoras

- [ ] Logs de rendimiento (tiempo de respuesta)
- [ ] Métricas de uso (mensajes por sesión)
- [ ] Alertas automáticas para errores críticos
- [ ] Dashboard de monitoreo web
- [ ] Logs estructurados (JSON)

---

**💡 Tip**: Si ves "No se puede procesar tu mensaje", revisa los logs con `python monitor_logs.py` para identificar el problema específico.