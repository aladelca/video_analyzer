from django.db import models
import numpy as np
import json


class Video(models.Model):
    """Modelo para almacenar información del video"""
    video_id = models.CharField(max_length=100, unique=True)
    title = models.CharField(max_length=500, blank=True)
    description = models.TextField(blank=True)
    duration = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.video_id} - {self.title}"


class Subtitle(models.Model):
    """Modelo para almacenar subtítulos individuales"""
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='subtitles')
    text = models.TextField()
    start_time = models.FloatField()
    duration = models.FloatField()
    end_time = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['start_time']
        indexes = [
            models.Index(fields=['video', 'start_time']),
        ]
    
    def __str__(self):
        return f"{self.video.video_id} - {self.start_time:.2f}s: {self.text[:50]}..."


class SubtitleEmbedding(models.Model):
    """Modelo para almacenar embeddings de los subtítulos"""
    subtitle = models.OneToOneField(Subtitle, on_delete=models.CASCADE, related_name='embedding')
    embedding_vector = models.TextField()  # JSON string del vector
    model_name = models.CharField(max_length=100, default='all-MiniLM-L6-v2')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def set_embedding(self, vector):
        """Convierte el vector numpy a JSON string para almacenar"""
        self.embedding_vector = json.dumps(vector.tolist())
    
    def get_embedding(self):
        """Convierte el JSON string de vuelta a vector numpy"""
        return np.array(json.loads(self.embedding_vector))
    
    def __str__(self):
        return f"Embedding for: {self.subtitle.text[:30]}..."


class ChatSession(models.Model):
    """Modelo para almacenar sesiones de chat"""
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='chat_sessions')
    session_id = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"Session {self.session_id} - {self.video.video_id}"


class ChatMessage(models.Model):
    """Modelo para almacenar mensajes del chat"""
    MESSAGE_TYPES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
    ]
    
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['timestamp']
    
    def __str__(self):
        return f"{self.message_type}: {self.content[:50]}..."


class SearchQuery(models.Model):
    """Modelo para almacenar consultas de búsqueda semántica"""
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='search_queries')
    query_text = models.TextField()
    results_count = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Query: {self.query_text[:50]}... - {self.results_count} results"