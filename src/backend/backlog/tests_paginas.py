import io
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from .models import Categoria, Filme, ItemBacklog, TipoCategoria

Usuario = get_user_model()


class PaginasTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = Usuario.objects.create_user("ana")
        cls.outro = Usuario.objects.create_user("bia")
        cls.admin = Usuario.objects.create_superuser("equipe")
        tipo_genero = TipoCategoria.objects.get(nome=TipoCategoria.GENERO)
        cls.drama = Categoria.objects.create(nome="Drama", tipo=tipo_genero)
        cls.acao = Categoria.objects.create(nome="Ação", tipo=tipo_genero)
        cls.filme = Filme.objects.create(titulo="Central do Brasil", ano_lancamento=1998)
        cls.filme.generos.add(cls.drama)
        cls.segundo = Filme.objects.create(titulo="Segundo filme", ano_lancamento=2025)
        cls.segundo.generos.add(cls.acao)
        ItemBacklog.objects.create(
            usuario=cls.usuario, filme=cls.filme, status=ItemBacklog.ASSISTIDO,
            nota=5, comentario="Boa fotografia",
        )
        ItemBacklog.objects.create(
            usuario=cls.outro, filme=cls.segundo, status=ItemBacklog.ABANDONADO,
            nota=2, comentario="Registro da outra conta",
        )

    def test_catalogo_redireciona_visitante_para_login(self):
        url = reverse("catalogo")
        self.assertRedirects(self.client.get(url), f"{reverse('contas:entrar')}?next={url}")

    def test_busca_aplica_titulo_sem_diferenciar_maiusculas_e_filtros(self):
        self.client.force_login(self.usuario)
        resposta = self.client.get(
            reverse("catalogo"),
            {"q": "CENTRAL", "genero": self.drama.pk, "ano": 1998, "avaliacao": "4.50"},
        )
        self.assertEqual(list(resposta.context["filmes"]), [self.filme])
        detalhe = self.client.get(reverse("filme-detalhe", args=[self.filme.pk]))
        self.assertContains(detalhe, self.filme.titulo)
        self.assertContains(detalhe, "Assistido")

    def test_filtro_invalido_avisa_e_aplica_campos_validos(self):
        self.client.force_login(self.usuario)
        resposta = self.client.get(reverse("catalogo"), {"q": "central", "ano": "errado"})
        self.assertEqual(list(resposta.context["filmes"]), [self.filme])
        self.assertContains(resposta, "Confira os filtros acima")

    def test_paginacao_preserva_o_termo_da_busca(self):
        Filme.objects.bulk_create(
            [Filme(titulo=f"Mostra {numero:02}") for numero in range(21)]
        )
        self.client.force_login(self.usuario)
        resposta = self.client.get(reverse("catalogo"), {"q": "Mostra"})
        self.assertEqual(len(resposta.context["filmes"]), 20)
        self.assertContains(resposta, "q=Mostra&amp;page=2")
        segunda = self.client.get(reverse("catalogo"), {"q": "Mostra", "page": 2})
        self.assertEqual(len(segunda.context["filmes"]), 1)

    def test_cadastro_exige_permissao_e_titulo_ano_unicos(self):
        url = reverse("filme-novo")
        dados = {"titulo": "central do brasil", "ano_lancamento": 1998}
        self.client.force_login(self.usuario)
        self.assertEqual(self.client.post(url, dados).status_code, 403)

        self.client.force_login(self.admin)
        resposta = self.client.post(url, dados)
        self.assertIn("titulo", resposta.context["form"].errors)
        resposta = self.client.post(url, {"titulo": "Sem ano"})
        self.assertIn("ano_lancamento", resposta.context["form"].errors)

    def test_admin_cadastra_filme_com_poster_e_genero(self):
        self.client.force_login(self.admin)
        imagem = io.BytesIO()
        Image.new("RGB", (2, 2)).save(imagem, "PNG")
        poster = SimpleUploadedFile("poster.png", imagem.getvalue(), content_type="image/png")
        dados = {
            "titulo": "Sessão de cinema", "ano_lancamento": 2024, "sinopse": "Sinopse",
            "duracao": 90, "generos": [self.drama.pk], "poster": poster,
        }
        with tempfile.TemporaryDirectory() as pasta, self.settings(MEDIA_ROOT=pasta):
            resposta = self.client.post(reverse("filme-novo"), dados)
            filme = Filme.objects.get(titulo=dados["titulo"])
            self.assertRedirects(resposta, reverse("filme-detalhe", args=[filme.pk]))
            self.assertTrue(filme.poster.storage.exists(filme.poster.name))
            self.assertEqual(list(filme.generos.all()), [self.drama])

    def test_filme_rejeita_poster_fora_do_formato_ou_tamanho(self):
        self.client.force_login(self.admin)
        imagem = io.BytesIO()
        Image.new("RGB", (2, 2)).save(imagem, "GIF")
        dados = {"titulo": "Estreia", "ano_lancamento": 2024}
        for nome, conteudo in (
            ("poster.gif", imagem.getvalue()),
            ("poster.png", b"a" * (2 * 1024 * 1024 + 1)),
        ):
            with self.subTest(nome=nome):
                resposta = self.client.post(
                    reverse("filme-novo"),
                    {**dados, "poster": SimpleUploadedFile(nome, conteudo)},
                )
                self.assertIn("poster", resposta.context["form"].errors)
        self.assertFalse(Filme.objects.filter(titulo=dados["titulo"]).exists())

    def test_relatorio_exibe_apenas_dados_proprios_e_oferece_csv(self):
        self.client.force_login(self.usuario)
        resposta = self.client.get(reverse("relatorio"))
        relatorio = resposta.context["relatorio"]
        self.assertEqual(relatorio["totais_por_status"]["Assistido"], 1)
        self.assertEqual(relatorio["nota_media"], 5)
        self.assertEqual(relatorio["total_comentarios"], 1)
        self.assertContains(resposta, self.filme.titulo)
        self.assertNotContains(resposta, self.segundo.titulo)
        self.assertContains(resposta, reverse("relatorio-exportar"))

        resposta = self.client.get(reverse("relatorio"), {"usuario": self.outro.pk})
        self.assertEqual(resposta.status_code, 403)

    def test_admin_pode_consultar_relatorio_de_outro_usuario(self):
        self.client.force_login(self.admin)
        resposta = self.client.get(reverse("relatorio"), {"usuario": self.outro.pk})
        self.assertContains(resposta, self.segundo.titulo)
        self.assertNotContains(resposta, self.filme.titulo)
        self.assertNotContains(resposta, reverse("relatorio-exportar"))

    def test_relatorio_vazio_tem_totais_zerados(self):
        conta = Usuario.objects.create_user("sem-filmes")
        self.client.force_login(conta)
        resposta = self.client.get(reverse("relatorio"))
        self.assertEqual(resposta.context["relatorio"]["total"], 0)
        self.assertContains(resposta, "O backlog está vazio")
