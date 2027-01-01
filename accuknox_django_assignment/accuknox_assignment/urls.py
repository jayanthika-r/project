from django.urls import path
from demonstrations.views import home

urlpatterns = [path("", home, name="home")]
