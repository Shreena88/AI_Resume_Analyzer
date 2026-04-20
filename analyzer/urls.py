from django.urls import path
from . import views

urlpatterns = [
    path('', views.upload_view, name='upload'),
    path('analyze/', views.upload_view, name='analyze'),
    path('results/<int:result_id>/', views.results_view, name='results'),
]
