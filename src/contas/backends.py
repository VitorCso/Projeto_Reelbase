from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class EmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or "@" not in username or password is None:
            return None

        usuario_model = get_user_model()
        try:
            usuario = usuario_model.objects.get(email__iexact=username)
        except (usuario_model.DoesNotExist, usuario_model.MultipleObjectsReturned):
            usuario_model().set_password(password)
            return None

        if usuario.check_password(password) and self.user_can_authenticate(usuario):
            return usuario
        return None
