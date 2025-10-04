import openai
from typing import List, Dict, Any
from django.conf import settings
import json
import logging

# Configurar logger
logger = logging.getLogger('analyzer')


class VideoAnalysisAgent:
    """Agente LLM para análisis de videos basado en subtítulos"""
    
    def __init__(self):
        logger.info("🤖 Inicializando VideoAnalysisAgent...")
        
        if not settings.OPENAI_API_KEY:
            logger.error("❌ OPENAI_API_KEY no configurado en settings")
            raise ValueError("OPENAI_API_KEY no está configurado")
        
        try:
            self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            self.model = "gpt-4o-mini"  # Modelo más económico para análisis
            logger.info(f"✅ Cliente OpenAI inicializado con modelo: {self.model}")
        except Exception as e:
            logger.error(f"❌ Error inicializando cliente OpenAI: {str(e)}")
            raise
    
    def analyze_video_content(self, video_id: str, subtitles: List[Dict], query: str = None) -> Dict[str, Any]:
        """Analiza el contenido del video basado en los subtítulos"""
        logger.info(f"🔍 Iniciando análisis para video {video_id}")
        logger.info(f"📊 Subtítulos recibidos: {len(subtitles)}")
        logger.info(f"❓ Query: {query if query else 'Análisis general'}")
        
        try:
            # Preparar contexto de los subtítulos
            context = self._prepare_subtitles_context(subtitles)
            logger.info(f"✅ Contexto preparado: {len(context)} caracteres")
            
            if query:
                # Análisis específico basado en consulta
                logger.info("🎯 Realizando análisis específico...")
                return self._answer_specific_query(context, query, video_id)
            else:
                # Análisis general del video
                logger.info("📋 Realizando análisis general...")
                return self._generate_general_analysis(context, video_id)
        except Exception as e:
            logger.error(f"❌ Error en analyze_video_content: {str(e)}")
            return {
                'type': 'error',
                'error': f'Error en análisis: {str(e)}',
                'answer': 'Lo siento, hubo un error procesando tu consulta. Por favor, intenta de nuevo.'
            }
    
    def _prepare_subtitles_context(self, subtitles: List[Dict]) -> str:
        """Prepara el contexto de subtítulos para el LLM"""
        context_parts = []
        
        for subtitle in subtitles[:100]:  # Limitar a los primeros 100 subtítulos para evitar tokens excesivos
            timestamp = subtitle.get('start_time', 0)
            text = subtitle.get('text', '')
            context_parts.append(f"[{timestamp:.1f}s] {text}")
        
        return "\n".join(context_parts)
    
    def _answer_specific_query(self, context: str, query: str, video_id: str) -> Dict[str, Any]:
        """Responde una consulta específica sobre el video"""
        logger.info(f"🎯 Procesando consulta específica: {query[:100]}...")
        
        system_prompt = f"""Eres un asistente especializado en análisis de contenido de videos. 
        Tienes acceso a los subtítulos de un video y debes responder preguntas específicas del usuario.
        
        Video ID: {video_id}
        
        Instrucciones:
        1. Analiza los subtítulos proporcionados para responder la pregunta del usuario
        2. Proporciona respuestas precisas y detalladas
        3. Incluye timestamps relevantes cuando sea apropiado
        4. Si la información no está disponible en los subtítulos, indícalo claramente
        5. Responde en español
        
        Subtítulos del video:
        {context[:8000]}  # Limitar tokens de contexto
        """
        
        logger.info(f"📝 Prompt del sistema preparado: {len(system_prompt)} caracteres")
        
        try:
            logger.info(f"🚀 Enviando request a OpenAI API...")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            answer = response.choices[0].message.content
            logger.info(f"✅ Respuesta recibida de OpenAI: {len(answer)} caracteres")
            logger.debug(f"📄 Respuesta completa: {answer[:200]}...")
            
            return {
                "type": "query_response",
                "query": query,
                "answer": answer,
                "video_id": video_id
            }
            
        except Exception as e:
            logger.error(f"❌ Error en OpenAI API: {str(e)}")
            return {
                "type": "error",
                "error": f"Error procesando consulta: {str(e)}",
                "query": query
            }
    
    def _generate_general_analysis(self, context: str, video_id: str) -> Dict[str, Any]:
        """Genera un análisis general del video"""
        
        system_prompt = f"""Eres un analista de contenido de videos especializado. 
        Analiza los subtítulos proporcionados y genera un análisis completo del contenido.
        
        Video ID: {video_id}
        
        Proporciona:
        1. Un resumen ejecutivo del contenido
        2. Temas principales identificados
        3. Patrones interesantes o notables
        4. Momentos destacados con timestamps
        5. Análisis del tono y estilo del contenido
        6. Sugerencias de preguntas que el usuario podría hacer
        
        Responde en español y en formato JSON estructurado.
        
        Subtítulos del video:
        {context[:8000]}  # Limitar tokens de contexto
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": "Analiza este video y proporciona un análisis completo."}
                ],
                max_tokens=1500,
                temperature=0.7
            )
            
            # Intentar parsear como JSON, si falla devolver como texto
            try:
                analysis = json.loads(response.choices[0].message.content)
            except json.JSONDecodeError:
                analysis = {
                    "resumen": response.choices[0].message.content,
                    "tipo": "texto_plano"
                }
            
            return {
                "type": "general_analysis",
                "video_id": video_id,
                "analysis": analysis
            }
            
        except Exception as e:
            return {
                "type": "error",
                "error": f"Error generando análisis: {str(e)}",
                "video_id": video_id
            }
    
    def find_patterns(self, subtitles: List[Dict], pattern_type: str = "general") -> Dict[str, Any]:
        """Encuentra patrones específicos en los subtítulos"""
        
        context = self._prepare_subtitles_context(subtitles)
        
        pattern_prompts = {
            "general": "Identifica patrones generales en el contenido, como repeticiones, temas recurrentes, o estructuras narrativas.",
            "emotional": "Analiza patrones emocionales, cambios de tono, y momentos de tensión o relajación.",
            "temporal": "Identifica patrones temporales, como ritmo del discurso, pausas, o estructura temporal del contenido.",
            "topics": "Identifica patrones temáticos, temas que se repiten, y la evolución de los temas a lo largo del video."
        }
        
        prompt = pattern_prompts.get(pattern_type, pattern_prompts["general"])
        
        system_prompt = f"""Eres un analista especializado en identificar patrones en contenido de video.
        
        {prompt}
        
        Proporciona:
        1. Patrones identificados con ejemplos específicos
        2. Timestamps donde ocurren estos patrones
        3. Análisis de la frecuencia e importancia de cada patrón
        4. Conclusiones sobre el significado de estos patrones
        
        Responde en español.
        
        Subtítulos del video:
        {context[:6000]}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Identifica patrones de tipo: {pattern_type}"}
                ],
                max_tokens=1200,
                temperature=0.7
            )
            
            return {
                "type": "pattern_analysis",
                "pattern_type": pattern_type,
                "patterns": response.choices[0].message.content
            }
            
        except Exception as e:
            return {
                "type": "error",
                "error": f"Error identificando patrones: {str(e)}",
                "pattern_type": pattern_type
            }
    
    def generate_summary(self, subtitles: List[Dict], summary_type: str = "brief") -> Dict[str, Any]:
        """Genera resúmenes del video"""
        
        context = self._prepare_subtitles_context(subtitles)
        
        summary_prompts = {
            "brief": "Genera un resumen breve y conciso del contenido principal.",
            "detailed": "Genera un resumen detallado que cubra todos los puntos importantes.",
            "key_points": "Identifica y lista los puntos clave más importantes del video.",
            "timeline": "Crea una línea de tiempo de los eventos principales con timestamps."
        }
        
        prompt = summary_prompts.get(summary_type, summary_prompts["brief"])
        
        system_prompt = f"""Eres un experto en crear resúmenes de contenido de video.
        
        {prompt}
        
        Responde en español y mantén un formato claro y organizado.
        
        Subtítulos del video:
        {context[:6000]}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Genera un resumen de tipo: {summary_type}"}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            return {
                "type": "summary",
                "summary_type": summary_type,
                "content": response.choices[0].message.content
            }
            
        except Exception as e:
            return {
                "type": "error",
                "error": f"Error generando resumen: {str(e)}",
                "summary_type": summary_type
            }


# Instancia global del agente
video_agent = VideoAnalysisAgent()