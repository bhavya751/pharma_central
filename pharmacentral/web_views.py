from django.views.generic import TemplateView


class HomeView(TemplateView):
    template_name = "home.html"


class StoryView(TemplateView):
    template_name = "story.html"

