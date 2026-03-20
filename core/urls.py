from django.urls import path

from core.views import ParseResumeView, ScrapeUrlView

urlpatterns = [
    path("parse-resume/", ParseResumeView.as_view(), name="parse-resume"),
    path("scrape/", ScrapeUrlView.as_view(), name="scrape-url"),
]

