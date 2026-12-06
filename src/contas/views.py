import logging

from django.contrib import messages
from django.db import DatabaseError, IntegrityError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.debug import sensitive_post_parameters
from django.views.generic import CreateView

from .forms import CadastroForm

logger = logging.getLogger(__name__)


@method_decorator(sensitive_post_parameters(), name="dispatch")
class CadastroView(CreateView):
    form_class = CadastroForm
    template_name = "contas/cadastro.html"
    success_url = reverse_lazy("contas:entrar")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("catalogo")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        try:
            resposta = super().form_valid(form)
        except IntegrityError:
            form.add_error(None, "Esse usuário ou e-mail já está cadastrado.")
            return self.form_invalid(form)
        except DatabaseError:
            logger.exception("Falha ao criar conta")
            form.add_error(None, "O cadastro está temporariamente indisponível.")
            return self.form_invalid(form)

        messages.success(self.request, "Conta criada. Entre para acessar o catálogo.")
        return resposta
