from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404, render
from django.db.models import Q
import uuid
import json
import logging

# Configurar logger
logger = logging.getLogger('analyzer')

from .models import Video, Subtitle, SubtitleEmbedding, ChatSession, ChatMessage, SearchQuery
from .serializers import (
    VideoSerializer, SubtitleSerializer, ChatSessionSerializer, 
    ChatMessageSerializer, SemanticSearchRequestSerializer,
    ChatRequestSerializer, AnalysisRequestSerializer
)
from .embeddings import embedding_service
from .llm_agent import video_agent


class VideoViewSet(viewsets.ModelViewSet):
    """ViewSet para manejar videos"""
    queryset = Video.objects.all()
    serializer_class = VideoSerializer
    
    @action(detail=True, methods=['get'])
    def subtitles(self, request, pk=None):
        """Obtiene todos los subtítulos de un video"""
        video = self.get_object()
        subtitles = video.subtitles.all()
        serializer = SubtitleSerializer(subtitles, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def generate_embeddings(self, request, pk=None):
        """Genera embeddings para todos los subtítulos del video"""
        video = self.get_object()
        subtitles = video.subtitles.all()
        
        if not subtitles.exists():
            return Response(
                {'error': 'No hay subtítulos para este video'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Generar embeddings para subtítulos que no los tienen
        processed_count = 0
        for subtitle in subtitles:
            if not hasattr(subtitle, 'embedding'):
                embedding_vector = embedding_service.add_subtitle_embedding(
                    subtitle.id, 
                    subtitle.text
                )
                
                # Guardar en la base de datos
                SubtitleEmbedding.objects.create(
                    subtitle=subtitle,
                    model_name=embedding_service.model_name
                )
                processed_count += 1
        
        return Response({
            'message': f'Procesados {processed_count} embeddings nuevos',
            'total_subtitles': subtitles.count(),
            'processed': processed_count
        })
    
    @action(detail=True, methods=['post'])
    def semantic_search(self, request, pk=None):
        """Búsqueda semántica en los subtítulos del video"""
        video = self.get_object()
        serializer = SemanticSearchRequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        query = serializer.validated_data['query']
        k = serializer.validated_data['k']
        
        # Realizar búsqueda semántica
        results = embedding_service.search_similar(query, k)
        
        # Obtener los subtítulos correspondientes
        subtitle_ids = [result[0] for result in results]
        subtitles = Subtitle.objects.filter(id__in=subtitle_ids)
        
        # Crear respuesta con scores
        search_results = []
        for subtitle in subtitles:
            # Encontrar el score correspondiente
            score = next((score for sub_id, score in results if sub_id == subtitle.id), 0.0)
            search_results.append({
                'subtitle': SubtitleSerializer(subtitle).data,
                'similarity_score': score
            })
        
        # Ordenar por score descendente
        search_results.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        # Guardar la consulta
        SearchQuery.objects.create(
            video=video,
            query_text=query,
            results_count=len(search_results)
        )
        
        return Response({
            'query': query,
            'results': search_results,
            'total_found': len(search_results)
        })


class ChatViewSet(viewsets.ModelViewSet):
    """ViewSet para manejar sesiones de chat"""
    queryset = ChatSession.objects.all()
    serializer_class = ChatSessionSerializer
    
    @action(detail=False, methods=['post'])
    def start_session(self, request):
        """Inicia una nueva sesión de chat para un video"""
        logger.info("🚀 Iniciando nueva sesión de chat...")
        
        video_id = request.data.get('video_id')
        logger.info(f"📹 Video ID solicitado: {video_id}")
        
        if not video_id:
            logger.error("❌ video_id no proporcionado")
            return Response(
                {'error': 'video_id es requerido'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            video = get_object_or_404(Video, video_id=video_id)
            logger.info(f"✅ Video encontrado: {video.title} (ID: {video.id})")
        except Exception as e:
            logger.error(f"❌ Error obteniendo video {video_id}: {str(e)}")
            return Response(
                {'error': 'Video no encontrado'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        session_id = str(uuid.uuid4())
        logger.info(f"🆔 Nuevo session_id generado: {session_id}")
        
        try:
            session = ChatSession.objects.create(
                video=video,
                session_id=session_id
            )
            logger.info(f"✅ Sesión creada exitosamente: {session.id}")
        except Exception as e:
            logger.error(f"❌ Error creando sesión: {str(e)}")
            return Response(
                {'error': 'Error creando sesión'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        serializer = self.get_serializer(session)
        logger.info(f"✅ Sesión iniciada exitosamente para video {video_id}")
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def send_message(self, request, pk=None):
        """Envía un mensaje en una sesión de chat"""
        logger.info(f"📨 Nuevo mensaje recibido en sesión {pk}")
        
        try:
            session = self.get_object()
            logger.info(f"✅ Sesión encontrada: {session.session_id} para video {session.video.video_id}")
        except Exception as e:
            logger.error(f"❌ Error obteniendo sesión {pk}: {str(e)}")
            return Response({'error': 'Sesión no encontrada'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = ChatRequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            logger.error(f"❌ Datos de mensaje inválidos: {serializer.errors}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        message = serializer.validated_data['message']
        logger.info(f"💬 Mensaje del usuario: {message[:100]}...")
        
        try:
            # Guardar mensaje del usuario
            user_message = ChatMessage.objects.create(
                session=session,
                message_type='user',
                content=message
            )
            logger.info(f"✅ Mensaje del usuario guardado con ID: {user_message.id}")
        except Exception as e:
            logger.error(f"❌ Error guardando mensaje del usuario: {str(e)}")
            return Response({'error': 'Error guardando mensaje'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        try:
            # Obtener subtítulos del video para contexto
            subtitles = session.video.subtitles.all()
            logger.info(f"📝 Obtenidos {subtitles.count()} subtítulos para contexto")
            
            subtitles_data = [
                {
                    'text': sub.text,
                    'start_time': sub.start_time,
                    'duration': sub.duration
                }
                for sub in subtitles
            ]
            logger.info(f"✅ Subtítulos preparados: {len(subtitles_data)} elementos")
        except Exception as e:
            logger.error(f"❌ Error obteniendo subtítulos: {str(e)}")
            return Response({'error': 'Error obteniendo subtítulos'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        try:
            # Generar respuesta del agente
            logger.info(f"🤖 Enviando consulta al agente LLM...")
            response = video_agent.analyze_video_content(
                session.video.video_id,
                subtitles_data,
                message
            )
            logger.info(f"✅ Respuesta del agente recibida: {response.get('type', 'unknown')}")
            logger.debug(f"🔍 Contenido de respuesta: {json.dumps(response, indent=2)}")
        except Exception as e:
            logger.error(f"❌ Error en agente LLM: {str(e)}")
            response = {
                'type': 'error',
                'error': f'Error en agente LLM: {str(e)}',
                'answer': 'Lo siento, hubo un error procesando tu consulta. Por favor, intenta de nuevo.'
            }
        
        try:
            # Guardar respuesta del asistente
            answer_content = response.get('answer', 'Error procesando la consulta')
            logger.info(f"💾 Guardando respuesta del asistente: {answer_content[:100]}...")
            
            assistant_message = ChatMessage.objects.create(
                session=session,
                message_type='assistant',
                content=answer_content
            )
            logger.info(f"✅ Respuesta del asistente guardada con ID: {assistant_message.id}")
        except Exception as e:
            logger.error(f"❌ Error guardando respuesta del asistente: {str(e)}")
            return Response({'error': 'Error guardando respuesta'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        logger.info(f"✅ Chat completado exitosamente para sesión {pk}")
        return Response({
            'user_message': ChatMessageSerializer(user_message).data,
            'assistant_message': ChatMessageSerializer(assistant_message).data,
            'analysis': response
        })


class AnalysisView(APIView):
    """Vista para análisis de videos"""
    
    def post(self, request, video_id):
        """Realiza análisis del video"""
        video = get_object_or_404(Video, video_id=video_id)
        serializer = AnalysisRequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        analysis_type = serializer.validated_data['analysis_type']
        
        # Obtener subtítulos
        subtitles = video.subtitles.all()
        subtitles_data = [
            {
                'text': sub.text,
                'start_time': sub.start_time,
                'duration': sub.duration
            }
            for sub in subtitles
        ]
        
        if not subtitles_data:
            return Response(
                {'error': 'No hay subtítulos para analizar'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Realizar análisis según el tipo
        if analysis_type == 'general':
            result = video_agent.analyze_video_content(
                video.video_id, 
                subtitles_data
            )
        elif analysis_type == 'patterns':
            pattern_type = serializer.validated_data.get('pattern_type', 'general')
            result = video_agent.find_patterns(subtitles_data, pattern_type)
        elif analysis_type == 'summary':
            summary_type = serializer.validated_data.get('summary_type', 'brief')
            result = video_agent.generate_summary(subtitles_data, summary_type)
        elif analysis_type == 'query':
            query = serializer.validated_data.get('query')
            if not query:
                return Response(
                    {'error': 'Query es requerido para análisis de consulta'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            result = video_agent.analyze_video_content(
                video.video_id, 
                subtitles_data, 
                query
            )
        else:
            return Response(
                {'error': 'Tipo de análisis no válido'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return Response(result)


class SubtitleViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet para consultar subtítulos"""
    queryset = Subtitle.objects.all()
    serializer_class = SubtitleSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        video_id = self.request.query_params.get('video_id')
        if video_id:
            queryset = queryset.filter(video__video_id=video_id)
        return queryset


def index_view(request):
    """Vista principal para el frontend"""
    return render(request, 'analyzer/index.html')