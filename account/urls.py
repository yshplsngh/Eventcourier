from django.urls import path

from .views import GoogleCallbackView, GoogleRedirectView, MeView

urlpatterns = [
    path("auth/google/", GoogleRedirectView.as_view(), name="google-login"),
    path("auth/google/callback/",
         GoogleCallbackView.as_view(), name="google-callback"),
    path("auth/me/", MeView.as_view(), name="me"),
]
