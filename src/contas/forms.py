from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm, UsernameField
from django.db import transaction

from .models import EmailCadastro


class CadastroForm(UserCreationForm):
    email = forms.EmailField(label="E-mail", max_length=254)

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if (
            self.Meta.model.objects.filter(email__iexact=email).exists()
            or EmailCadastro.objects.filter(email=email).exists()
        ):
            raise forms.ValidationError("Já existe uma conta com este e-mail.")
        return email

    def save(self, commit=True):
        usuario = super().save(commit=False)
        if commit:
            with transaction.atomic():
                usuario.save()
                EmailCadastro.objects.create(email=usuario.email, usuario=usuario)
        return usuario


class LoginForm(AuthenticationForm):
    username = UsernameField(
        label="Nome de usuário ou e-mail",
        max_length=254,
        widget=forms.TextInput(attrs={"autocomplete": "username", "autofocus": True}),
    )
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Confira o usuário ou e-mail e a senha e tente novamente.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        identificador = self.fields["username"]
        identificador.max_length = 254
        identificador.widget.attrs["maxlength"] = identificador.max_length
