from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Categoria, Filme, TipoCategoria

Usuario = get_user_model()


class CategoriasTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana = Usuario.objects.create_user("ana")
        cls.admin = Usuario.objects.create_superuser("equipe")
        cls.genero = TipoCategoria.objects.get(nome=TipoCategoria.GENERO)
        cls.drama = Categoria.objects.create(nome="Drama", tipo=cls.genero)
        cls.acao = Categoria.objects.create(nome="Ação", tipo=cls.genero)
        cls.so_drama = Filme.objects.create(titulo="Central do Brasil", ano_lancamento=1998)
        cls.so_drama.generos.add(cls.drama)
        cls.dois_generos = Filme.objects.create(titulo="Cidade de Deus", ano_lancamento=2002)
        cls.dois_generos.generos.add(cls.drama, cls.acao)

    def setUp(self):
        self.client.force_login(self.admin)

    def test_usuario_comum_nao_acessa(self):
        self.client.force_login(self.ana)
        self.assertEqual(self.client.get(reverse("categorias")).status_code, 403)
        self.assertEqual(self.client.post(reverse("categorias"), {"nome": "Terror", "tipo": self.genero.pk}).status_code, 403)
        self.assertFalse(Categoria.objects.filter(nome="Terror").exists())

    # UC08
    def test_cria_categoria(self):
        resposta = self.client.post(reverse("categorias"), {"nome": "Terror", "tipo": self.genero.pk})
        self.assertRedirects(resposta, reverse("categorias"))
        self.assertTrue(Categoria.objects.filter(nome="Terror", tipo=self.genero).exists())

    def test_recusa_nome_vazio_ou_repetido_no_tipo(self):
        self.assertEqual(self.client.post(reverse("categorias"), {"nome": "", "tipo": self.genero.pk}).status_code, 400)
        self.assertEqual(self.client.post(reverse("categorias"), {"nome": "drama", "tipo": self.genero.pk}).status_code, 400)
        self.assertEqual(Categoria.objects.filter(nome__iexact="drama").count(), 1)

    # UC09
    def test_altera_nome_e_filmes_mostram_o_novo(self):
        resposta = self.client.post(reverse("categoria-editar", args=[self.drama.pk]), {"nome": "Drama nacional", "tipo": self.genero.pk})
        self.assertRedirects(resposta, reverse("categorias"))
        self.assertEqual(list(self.so_drama.generos.values_list("nome", flat=True)), ["Drama nacional"])

    def test_alteracao_recusa_nome_ja_existente(self):
        resposta = self.client.post(reverse("categoria-editar", args=[self.drama.pk]), {"nome": "Ação", "tipo": self.genero.pk})
        self.assertEqual(resposta.status_code, 400)
        self.drama.refresh_from_db()
        self.assertEqual(self.drama.nome, "Drama")

    # UC10
    def test_confirmacao_mostra_total_e_filmes_que_ficam_sem_genero(self):
        resposta = self.client.get(reverse("categoria-remover", args=[self.drama.pk]))
        self.assertContains(resposta, "2 filmes usam esta categoria")
        self.assertContains(resposta, "Central do Brasil")
        self.assertNotContains(resposta, "<li>Cidade de Deus</li>", html=True)

    def test_remove_categoria_sem_excluir_filmes(self):
        resposta = self.client.post(reverse("categoria-remover", args=[self.drama.pk]))
        self.assertRedirects(resposta, reverse("categorias"))
        self.assertFalse(Categoria.objects.filter(pk=self.drama.pk).exists())
        self.assertEqual(Filme.objects.count(), 2)
        self.assertEqual(list(self.dois_generos.generos.all()), [self.acao])
        self.assertFalse(self.so_drama.generos.exists())
