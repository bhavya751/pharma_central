from django.urls import path

from .web_views import HomeView, StoryView

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("story/", StoryView.as_view(), name="story"),
]

