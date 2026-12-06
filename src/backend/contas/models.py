from django.conf import settings
from django.db import models


class EmailCadastro(models.Model):
    email = models.EmailField(unique=True)
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
