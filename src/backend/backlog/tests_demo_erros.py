import os
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings

from .models import Categoria, Filme, ItemBacklog, Lista, TipoCategoria

SENHA = "Demonstra!2026"


class PopularDemoTests(TestCase):
    def rodar(self):
        with mock.patch.dict(os.environ, {"DEMO_PASSWORD": SENHA}):
            call_command("popular_demo", stdout=StringIO())

    def test_cria_dados_e_e_idempotente(self):
        self.rodar()
        contagens = (Filme.objects.count(), Categoria.objects.count(), ItemBacklog.objects.count(), Lista.objects.count())
        self.rodar()
        self.assertEqual(
            (Filme.objects.count(), Categoria.objects.count(), ItemBacklog.objects.count(), Lista.objects.count()),
            contagens,
        )
        self.assertEqual(contagens, (20, 10, 13, 2))

    def test_filmes_tem_a_chave_do_cadastro_manual(self):
        from .descobrir import chave_cadastro

        self.rodar()
        matrix = Filme.objects.get(titulo="Matrix")
        self.assertEqual(matrix.chave_cadastro, chave_cadastro("Matrix", 1999))
        self.assertFalse(Filme.objects.filter(chave_cadastro__isnull=True).exists())

    def test_contas_e_permissoes(self):
        self.rodar()
        usuarios = get_user_model().objects
        self.assertTrue(usuarios.get(username="demo_ana").check_password(SENHA))
        admin = usuarios.get(username="demo_admin")
        self.assertTrue(admin.is_staff)
        self.assertFalse(admin.is_superuser)
        self.assertTrue(admin.has_perm("backlog.add_filme"))
        self.assertTrue(admin.has_perm("backlog.add_categoria"))
        self.assertFalse(usuarios.get(username="demo_bruno").is_staff)

    def test_preserva_filme_existente_e_corrige_genero_em_maiusculas(self):
        tipo, _ = TipoCategoria.objects.get_or_create(nome=TipoCategoria.GENERO)
        drama = Categoria.objects.create(tipo=tipo, nome="DRAMA")
        central = Filme.objects.create(titulo="Central do Brasil", ano_lancamento=1998, sinopse="Texto da equipe.")
        central.generos.add(drama)
        self.rodar()
        central.refresh_from_db()
        drama.refresh_from_db()
        self.assertEqual(central.sinopse, "Texto da equipe.")
        self.assertEqual(drama.nome, "Drama")
        self.assertEqual(Filme.objects.filter(titulo="Central do Brasil").count(), 1)
        self.assertEqual(Categoria.objects.filter(nome__iexact="drama").count(), 1)

    def test_sem_senha_ou_senha_fraca(self):
        with mock.patch.dict(os.environ, {"DEMO_PASSWORD": ""}):
            with self.assertRaisesMessage(CommandError, "DEMO_PASSWORD"):
                call_command("popular_demo", stdout=StringIO())
        with mock.patch.dict(os.environ, {"DEMO_PASSWORD": "123"}):
            with self.assertRaises(CommandError):
                call_command("popular_demo", stdout=StringIO())
        self.assertFalse(get_user_model().objects.filter(username__startswith="demo_").exists())


@override_settings(DEBUG=False, ALLOWED_HOSTS=["testserver"])
class PaginasDeErroTests(TestCase):
    def test_404_com_a_identidade_do_reelbase(self):
        resposta = self.client.get("/rota-que-nao-existe/")
        self.assertEqual(resposta.status_code, 404)
        self.assertContains(resposta, "Página não encontrada.", status_code=404)
        self.assertContains(resposta, "Ir para o catálogo", status_code=404)

    def test_500_renderiza_sem_contexto(self):
        from django.views.defaults import server_error
        from django.test import RequestFactory

        resposta = server_error(RequestFactory().get("/"))
        self.assertEqual(resposta.status_code, 500)
        self.assertIn("Algo deu errado do nosso lado.", resposta.content.decode())
