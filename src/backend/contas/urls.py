from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .forms import LoginForm
from .views import CadastroView

app_name = "contas"

urlpatterns = [
    path("cadastro/", CadastroView.as_view(), name="cadastro"),
    path(
        "entrar/",
        LoginView.as_view(template_name="contas/entrar.html", authentication_form=LoginForm),
        name="entrar",
    ),
    path("sair/", LogoutView.as_view(), name="sair"),
]
