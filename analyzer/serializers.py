from rest_framework import serializers
from .models import Video, Subtitle, SubtitleEmbedding, ChatSession, ChatMessage, SearchQuery


class VideoSerializer(serializers.ModelSerializer):
    subtitle_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Video
        fields = ['id', 'video_id', 'title', 'description', 'duration', 'created_at', 'updated_at', 'subtitle_count']
    
    def get_subtitle_count(self, obj):
        return obj.subtitles.count()


class SubtitleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subtitle
        fields = ['id', 'text', 'start_time', 'duration', 'end_time', 'created_at']


class SubtitleWithEmbeddingSerializer(serializers.ModelSerializer):
    has_embedding = serializers.SerializerMethodField()
    
    class Meta:
        model = Subtitle
        fields = ['id', 'text', 'start_time', 'duration', 'end_time', 'created_at', 'has_embedding']
    
    def get_has_embedding(self, obj):
        return hasattr(obj, 'embedding')


class ChatSessionSerializer(serializers.ModelSerializer):
    message_count = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatSession
        fields = ['id', 'session_id', 'video', 'created_at', 'updated_at', 'message_count', 'last_message']
    
    def get_message_count(self, obj):
        return obj.messages.count()
    
    def get_last_message(self, obj):
        last_msg = obj.messages.last()
        if last_msg:
            return {
                'content': last_msg.content[:100] + '...' if len(last_msg.content) > 100 else last_msg.content,
                'message_type': last_msg.message_type,
                'timestamp': last_msg.timestamp
            }
        return None


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ['id', 'message_type', 'content', 'timestamp']


class SearchQuerySerializer(serializers.ModelSerializer):
    class Meta:
        model = SearchQuery
        fields = ['id', 'query_text', 'results_count', 'created_at']


class SemanticSearchRequestSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=500)
    k = serializers.IntegerField(default=10, min_value=1, max_value=50)


class ChatRequestSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=2000)
    session_id = serializers.CharField(max_length=100, required=False)


class AnalysisRequestSerializer(serializers.Serializer):
    analysis_type = serializers.ChoiceField(choices=[
        ('general', 'Análisis General'),
        ('patterns', 'Patrones'),
        ('summary', 'Resumen'),
        ('query', 'Consulta Específica')
    ])
    query = serializers.CharField(max_length=1000, required=False)
    pattern_type = serializers.ChoiceField(choices=[
        ('general', 'General'),
        ('emotional', 'Emocional'),
        ('temporal', 'Temporal'),
        ('topics', 'Temático')
    ], required=False)
    summary_type = serializers.ChoiceField(choices=[
        ('brief', 'Breve'),
        ('detailed', 'Detallado'),
        ('key_points', 'Puntos Clave'),
        ('timeline', 'Línea de Tiempo')
    ], required=False)