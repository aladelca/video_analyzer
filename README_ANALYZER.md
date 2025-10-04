# 🎬 Analizador de Videos - Chat Semántico

Una aplicación Django completa para análisis semántico de subtítulos de videos usando embeddings y LLM.

## 🚀 Características

- **Búsqueda Semántica**: Encuentra contenido relevante usando embeddings con sentence-transformers
- **Chat Inteligente**: Interfaz de chat con agente LLM para análisis conversacional
- **Análisis Automático**: Genera resúmenes, identifica patrones y analiza contenido
- **API REST**: Endpoints completos para integración con otras aplicaciones
- **Frontend Moderno**: Interfaz web responsive y fácil de usar

## 🛠️ Tecnologías

- **Backend**: Django 5.2 + Django REST Framework
- **IA/ML**: sentence-transformers, PyTorch, FAISS
- **LLM**: OpenAI GPT-4o-mini
- **Base de Datos**: SQLite (desarrollo)
- **Frontend**: HTML5, CSS3, JavaScript vanilla

## 📋 Requisitos

- Python 3.8+
- OpenAI API Key
- FFmpeg (para extracción de videos)

## 🔧 Instalación

1. **Clonar e instalar dependencias**:
```bash
pip install -r requirements.txt
```

2. **Configurar variables de entorno**:
```bash
cp .env.example .env
# Editar .env con tu OpenAI API Key
```

3. **Configurar base de datos**:
```bash
python manage.py migrate
```

4. **Importar datos existentes**:
```bash
python manage.py import_subtitles --generate-embeddings
```

5. **Ejecutar servidor**:
```bash
python manage.py runserver
```

## 🎯 Uso

### Interfaz Web
Accede a `http://localhost:8000` para usar la interfaz web completa.

### API Endpoints

#### Videos
- `GET /api/videos/` - Listar videos
- `GET /api/videos/{id}/subtitles/` - Obtener subtítulos
- `POST /api/videos/{id}/semantic_search/` - Búsqueda semántica
- `POST /api/videos/{id}/generate_embeddings/` - Generar embeddings

#### Chat
- `POST /api/chat/start_session/` - Iniciar sesión de chat
- `POST /api/chat/{session_id}/send_message/` - Enviar mensaje

#### Análisis
- `POST /api/analysis/{video_id}/` - Análisis del video

### Ejemplos de Uso

#### Búsqueda Semántica
```bash
curl -X POST http://localhost:8000/api/videos/1/semantic_search/ \
  -H "Content-Type: application/json" \
  -d '{"query": "exorcismos y posesiones", "k": 5}'
```

#### Análisis General
```bash
curl -X POST http://localhost:8000/api/analysis/NkNrSJvxdqk/ \
  -H "Content-Type: application/json" \
  -d '{"analysis_type": "general"}'
```

#### Chat
```bash
# Iniciar sesión
curl -X POST http://localhost:8000/api/chat/start_session/ \
  -H "Content-Type: application/json" \
  -d '{"video_id": "NkNrSJvxdqk"}'

# Enviar mensaje
curl -X POST http://localhost:8000/api/chat/{session_id}/send_message/ \
  -H "Content-Type: application/json" \
  -d '{"message": "¿De qué trata este video?"}'
```

## 📊 Tipos de Análisis

### 1. Análisis General
Proporciona un resumen completo del contenido del video.

### 2. Resúmenes
- **Breve**: Resumen conciso
- **Detallado**: Análisis completo
- **Puntos Clave**: Lista de puntos importantes
- **Línea de Tiempo**: Cronología de eventos

### 3. Patrones
- **General**: Patrones generales del contenido
- **Emocional**: Análisis de tono y emociones
- **Temporal**: Patrones de tiempo y ritmo
- **Temático**: Evolución de temas

### 4. Búsqueda Semántica
Encuentra contenido relevante usando similitud semántica.

## 🔍 Comandos de Gestión

### Importar Subtítulos
```bash
python manage.py import_subtitles --file path/to/captions.jsonl --video-id VIDEO_ID --title "Título del Video" --generate-embeddings
```

### Generar Embeddings
```bash
python manage.py shell
>>> from analyzer.embeddings import embedding_service
>>> embedding_service.rebuild_index(subtitles_data)
```

## 🏗️ Estructura del Proyecto

```
video_analyzer/
├── analyzer/
│   ├── models.py          # Modelos de datos
│   ├── views.py           # Vistas y API
│   ├── serializers.py     # Serializers DRF
│   ├── embeddings.py      # Servicio de embeddings
│   ├── llm_agent.py       # Agente LLM
│   ├── management/        # Comandos personalizados
│   └── templates/         # Templates HTML
├── video_analyzer/
│   ├── settings.py        # Configuración Django
│   └── urls.py           # URLs principales
├── static/               # Archivos estáticos
├── data/                 # Índices FAISS
└── output/              # Datos de video existentes
```

## 🔧 Configuración Avanzada

### Modelos de Embeddings
El sistema usa `all-MiniLM-L6-v2` por defecto. Para cambiar:

```python
# En analyzer/embeddings.py
embedding_service = EmbeddingService('nombredelmodelo')
```

### Modelos LLM
Configurar en `analyzer/llm_agent.py`:

```python
self.model = "gpt-4"  # Cambiar modelo OpenAI
```

### Base de Datos
Para producción, cambiar a PostgreSQL en `settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'video_analyzer',
        'USER': 'usuario',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## 🚨 Solución de Problemas

### Error de OpenAI API
- Verificar que `OPENAI_API_KEY` esté configurado en `.env`
- Verificar que la API key sea válida

### Error de Embeddings
- Verificar que PyTorch esté instalado correctamente
- Verificar espacio en disco para modelos

### Error de FAISS
- Verificar que `faiss-cpu` esté instalado
- Verificar permisos de escritura en directorio `data/`

## 📈 Rendimiento

- **Embeddings**: ~1000 subtítulos/segundo
- **Búsqueda**: <100ms para consultas típicas
- **LLM**: 2-5 segundos por respuesta
- **Memoria**: ~500MB para 2000 subtítulos

## 🤝 Contribuir

1. Fork el proyecto
2. Crear rama para feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver `LICENSE` para más detalles.

## 🆘 Soporte

Para soporte y preguntas:
- Crear un issue en GitHub
- Contactar al desarrollador

---

**¡Disfruta analizando tus videos! 🎬✨**