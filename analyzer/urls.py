from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'videos', views.VideoViewSet)
router.register(r'chat', views.ChatViewSet)
router.register(r'subtitles', views.SubtitleViewSet)

urlpatterns = [
    path('', views.index_view, name='index'),
    path('api/', include(router.urls)),
    path('api/analysis/<str:video_id>/', views.AnalysisView.as_view(), name='analysis'),
]