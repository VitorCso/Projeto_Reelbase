from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

Usuario = get_user_model()
SENHA_TESTE = "Frase-local-de-cinema-57!"


class ContasTests(TestCase):
    def dados_cadastro(self, usuario="cinema", email="Cinema@example.com"):
        return {
            "username": usuario,
            "email": email,
            "password1": SENHA_TESTE,
            "password2": SENHA_TESTE,
        }

    def test_cadastro_cria_conta_comum_com_senha_com_hash(self):
        dados = {**self.dados_cadastro(), "is_staff": True}
        resposta = self.client.post(reverse("contas:cadastro"), dados)

        self.assertRedirects(resposta, reverse("contas:entrar"))
        usuario = Usuario.objects.get(username="cinema")
        self.assertFalse(usuario.is_staff)
        self.assertEqual(usuario.email, "cinema@example.com")
        self.assertNotEqual(usuario.password, SENHA_TESTE)
        self.assertTrue(usuario.check_password(SENHA_TESTE))

    def test_cadastro_rejeita_email_existente_e_senha_curta(self):
        Usuario.objects.create_user(username="outra", email="cinema@example.com")
        resposta = self.client.post(reverse("contas:cadastro"), self.dados_cadastro())
        self.assertIn("email", resposta.context["form"].errors)

        dados = self.dados_cadastro(email="novo@example.com")
        dados.update(password1="a1", password2="a1")
        resposta = self.client.post(reverse("contas:cadastro"), dados)
        self.assertIn("password2", resposta.context["form"].errors)
        self.assertFalse(Usuario.objects.filter(username="cinema").exists())

    def test_login_por_usuario_ou_email_cria_sessao_para_api(self):
        usuario = Usuario.objects.create_user(
            "cinema", email="cinema@example.com", password=SENHA_TESTE
        )
        for identificador in ("cinema", "CINEMA@example.com"):
            with self.subTest(identificador=identificador):
                self.client.logout()
                resposta = self.client.post(
                    reverse("contas:entrar"),
                    {"username": identificador, "password": SENHA_TESTE},
                )
                self.assertRedirects(resposta, reverse("catalogo"))
                self.assertEqual(self.client.session["_auth_user_id"], str(usuario.pk))
                self.assertEqual(self.client.get("/api/backlog/").status_code, 200)

    def test_conta_inativa_e_login_incorreto_recebem_a_mesma_mensagem(self):
        Usuario.objects.create_user(
            "cinema", email="cinema@example.com", password=SENHA_TESTE, is_active=False
        )
        erros = []
        for email in ("cinema@example.com", "ausente@example.com"):
            resposta = self.client.post(
                reverse("contas:entrar"), {"username": email, "password": SENHA_TESTE}
            )
            erros.append(resposta.context["form"].non_field_errors())
        self.assertEqual(erros[0], erros[1])
        self.assertTrue(erros[0])

    def test_logout_requer_post_com_csrf_e_limpa_sessao(self):
        usuario = Usuario.objects.create_user("cinema")
        navegador = Client(enforce_csrf_checks=True)
        navegador.force_login(usuario)
        url = reverse("contas:sair")
        self.assertEqual(navegador.get(url).status_code, 405)
        self.assertEqual(navegador.post(url).status_code, 403)
        navegador.get(reverse("catalogo"))
        resposta = navegador.post(url, {"csrfmiddlewaretoken": navegador.cookies["csrftoken"].value})
        self.assertRedirects(resposta, reverse("inicio"))
        self.assertNotIn("_auth_user_id", navegador.session)
