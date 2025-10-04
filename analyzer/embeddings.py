import numpy as np
import faiss
import json
from sentence_transformers import SentenceTransformer
from typing import List, Tuple, Optional
import os
from django.conf import settings
import pickle


class EmbeddingService:
    """Servicio para manejar embeddings y búsqueda semántica"""
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.dimension = 384  # Dimensión del modelo all-MiniLM-L6-v2
        self.index = None
        self.index_path = os.path.join(settings.BASE_DIR, 'data', 'faiss_index.pkl')
        self._load_or_create_index()
    
    def _load_or_create_index(self):
        """Carga el índice FAISS existente o crea uno nuevo"""
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        
        if os.path.exists(self.index_path):
            try:
                with open(self.index_path, 'rb') as f:
                    data = pickle.load(f)
                    self.index = data['index']
                    self.subtitle_ids = data['subtitle_ids']
                print(f"Índice FAISS cargado con {self.index.ntotal} vectores")
            except Exception as e:
                print(f"Error cargando índice FAISS: {e}")
                self._create_new_index()
        else:
            self._create_new_index()
    
    def _create_new_index(self):
        """Crea un nuevo índice FAISS"""
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner Product para similitud coseno
        self.subtitle_ids = []
        print("Nuevo índice FAISS creado")
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """Genera embedding para un texto"""
        return self.model.encode([text])[0]
    
    def add_subtitle_embedding(self, subtitle_id: int, text: str) -> np.ndarray:
        """Añade un embedding de subtítulo al índice"""
        embedding = self.generate_embedding(text)
        
        # Normalizar para similitud coseno
        embedding = embedding / np.linalg.norm(embedding)
        
        # Añadir al índice FAISS
        self.index.add(embedding.reshape(1, -1))
        self.subtitle_ids.append(subtitle_id)
        
        # Guardar el índice
        self._save_index()
        
        return embedding
    
    def search_similar(self, query: str, k: int = 10) -> List[Tuple[int, float]]:
        """Busca subtítulos similares a la consulta"""
        if self.index.ntotal == 0:
            return []
        
        # Generar embedding de la consulta
        query_embedding = self.generate_embedding(query)
        query_embedding = query_embedding / np.linalg.norm(query_embedding)
        
        # Buscar en el índice
        scores, indices = self.index.search(query_embedding.reshape(1, -1), k)
        
        # Retornar resultados con IDs de subtítulos y scores
        results = []
        for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
            if idx < len(self.subtitle_ids):
                results.append((self.subtitle_ids[idx], float(score)))
        
        return results
    
    def _save_index(self):
        """Guarda el índice FAISS"""
        try:
            data = {
                'index': self.index,
                'subtitle_ids': self.subtitle_ids
            }
            with open(self.index_path, 'wb') as f:
                pickle.dump(data, f)
        except Exception as e:
            print(f"Error guardando índice FAISS: {e}")
    
    def rebuild_index(self, subtitles_data: List[dict]):
        """Reconstruye el índice completo con todos los subtítulos"""
        print("Reconstruyendo índice FAISS...")
        self._create_new_index()
        
        for subtitle_data in subtitles_data:
            self.add_subtitle_embedding(
                subtitle_data['id'],
                subtitle_data['text']
            )
        
        print(f"Índice reconstruido con {self.index.ntotal} vectores")


# Instancia global del servicio de embeddings
embedding_service = EmbeddingService()