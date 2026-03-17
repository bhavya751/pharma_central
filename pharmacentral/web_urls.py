from django.urls import path

from .web_views import HomeView

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
]

