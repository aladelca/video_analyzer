from django.core.management.base import BaseCommand
from django.db import transaction
import json
import os
from analyzer.models import Video, Subtitle
from analyzer.embeddings import embedding_service


class Command(BaseCommand):
    help = 'Importa subtítulos desde archivos JSONL existentes'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            help='Ruta al archivo JSONL de subtítulos',
            default='output/NkNrSJvxdqk/subtitles/captions.jsonl'
        )
        parser.add_argument(
            '--video-id',
            type=str,
            help='ID del video',
            default='NkNrSJvxdqk'
        )
        parser.add_argument(
            '--title',
            type=str,
            help='Título del video',
            default='Video de Análisis'
        )
        parser.add_argument(
            '--generate-embeddings',
            action='store_true',
            help='Generar embeddings automáticamente'
        )

    def handle(self, *args, **options):
        file_path = options['file']
        video_id = options['video_id']
        title = options['title']
        generate_embeddings = options['generate_embeddings']

        if not os.path.exists(file_path):
            self.stdout.write(
                self.style.ERROR(f'Archivo no encontrado: {file_path}')
            )
            return

        self.stdout.write(f'Importando subtítulos desde: {file_path}')

        # Crear o obtener el video
        video, created = Video.objects.get_or_create(
            video_id=video_id,
            defaults={
                'title': title,
                'description': f'Video importado desde {file_path}'
            }
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS(f'Video creado: {video.video_id}')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Video existente: {video.video_id}')
            )

        # Leer y procesar subtítulos
        subtitles_created = 0
        subtitles_updated = 0

        with open(file_path, 'r', encoding='utf-8') as f:
            with transaction.atomic():
                for line_num, line in enumerate(f, 1):
                    try:
                        data = json.loads(line.strip())
                        
                        # Calcular end_time
                        start_time = data.get('start', 0)
                        duration = data.get('duration', 0)
                        end_time = start_time + duration
                        
                        # Crear o actualizar subtítulo
                        subtitle, created = Subtitle.objects.get_or_create(
                            video=video,
                            start_time=start_time,
                            defaults={
                                'text': data.get('text', ''),
                                'duration': duration,
                                'end_time': end_time
                            }
                        )
                        
                        if created:
                            subtitles_created += 1
                        else:
                            # Actualizar si ya existe
                            subtitle.text = data.get('text', '')
                            subtitle.duration = duration
                            subtitle.end_time = end_time
                            subtitle.save()
                            subtitles_updated += 1
                        
                        # Generar embedding si se solicita
                        if generate_embeddings and created:
                            try:
                                embedding_vector = embedding_service.add_subtitle_embedding(
                                    subtitle.id,
                                    subtitle.text
                                )
                                
                                # Guardar embedding en la base de datos
                                from analyzer.models import SubtitleEmbedding
                                SubtitleEmbedding.objects.create(
                                    subtitle=subtitle,
                                    model_name=embedding_service.model_name
                                )
                                
                            except Exception as e:
                                self.stdout.write(
                                    self.style.WARNING(
                                        f'Error generando embedding para línea {line_num}: {e}'
                                    )
                                )
                        
                    except json.JSONDecodeError as e:
                        self.stdout.write(
                            self.style.WARNING(
                                f'Error parseando línea {line_num}: {e}'
                            )
                        )
                        continue
                    except Exception as e:
                        self.stdout.write(
                            self.style.ERROR(
                                f'Error procesando línea {line_num}: {e}'
                            )
                        )
                        continue

        self.stdout.write(
            self.style.SUCCESS(
                f'Importación completada:\n'
                f'  - Subtítulos creados: {subtitles_created}\n'
                f'  - Subtítulos actualizados: {subtitles_updated}\n'
                f'  - Total de subtítulos: {video.subtitles.count()}'
            )
        )

        if generate_embeddings:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Embeddings generados para {subtitles_created} subtítulos nuevos'
                )
            )