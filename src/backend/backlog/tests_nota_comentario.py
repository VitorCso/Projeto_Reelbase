from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Filme, ItemBacklog

Usuario = get_user_model()


class NotaEComentarioTests(TestCase):
    """UC18 a UC23."""

    @classmethod
    def setUpTestData(cls):
        cls.ana = Usuario.objects.create_user("ana")
        cls.bruno = Usuario.objects.create_user("bruno")
        cls.filme = Filme.objects.create(titulo="Central do Brasil", ano_lancamento=1998)

    def setUp(self):
        self.client.force_login(self.ana)

    def salvar(self, **dados):
        return self.client.post(reverse("filme-backlog-salvar", args=[self.filme.pk]), dados)

    def pagina(self):
        return self.client.get(reverse("filme-detalhe", args=[self.filme.pk]))

    def test_uc18_e_uc19_nota_aparece_com_a_media(self):
        ItemBacklog.objects.create(usuario=self.bruno, filme=self.filme, nota=2)
        self.salvar(nota="4")
        pagina = self.pagina()
        self.assertContains(pagina, "Sua nota: <strong>4 de 5</strong>", html=True)
        self.assertContains(pagina, "Nota média 3,0")
        self.salvar(nota="5")
        self.assertEqual(ItemBacklog.objects.get(usuario=self.ana).nota, 5)

    def test_uc20_remover_nota_pede_confirmacao_e_mantem_o_resto(self):
        self.salvar(status=ItemBacklog.ASSISTIDO, nota="4", comentario="Gostei")
        url = reverse("filme-nota-remover", args=[self.filme.pk])
        self.assertContains(self.client.get(url), "Remover nota")
        self.assertEqual(ItemBacklog.objects.get(usuario=self.ana).nota, 4)
        self.assertRedirects(self.client.post(url), reverse("filme-detalhe", args=[self.filme.pk]))
        item = ItemBacklog.objects.get(usuario=self.ana)
        self.assertEqual((item.nota, item.status, item.comentario), (None, ItemBacklog.ASSISTIDO, "Gostei"))
        self.assertContains(self.pagina(), "sem avaliações")

    def test_uc20_sem_nota_nao_ha_o_que_remover(self):
        self.salvar(status=ItemBacklog.ASSISTIDO)
        self.assertEqual(self.client.post(reverse("filme-nota-remover", args=[self.filme.pk])).status_code, 404)

    def test_uc21_comentario_aparece_com_autor_e_data_para_todos(self):
        self.salvar(comentario="Filme <b>lindo</b>")
        item = ItemBacklog.objects.get(usuario=self.ana)
        self.assertIsNotNone(item.comentado_em)
        self.assertIsNone(item.comentario_editado_em)
        self.client.force_login(self.bruno)
        pagina = self.pagina()
        self.assertContains(pagina, "<strong>ana</strong>", html=True)
        self.assertContains(pagina, item.comentado_em.astimezone().strftime("%d/%m/%Y"))
        self.assertContains(pagina, "Filme &lt;b&gt;lindo&lt;/b&gt;")  # escape de HTML

    def test_uc22_editar_comentario_grava_a_data_de_edicao(self):
        self.salvar(comentario="Primeira versão")
        criado = ItemBacklog.objects.get(usuario=self.ana).comentado_em
        self.salvar(comentario="Segunda versão")
        item = ItemBacklog.objects.get(usuario=self.ana)
        self.assertEqual(item.comentado_em, criado)
        self.assertIsNotNone(item.comentario_editado_em)
        self.assertContains(self.pagina(), "editado em")

    def test_uc23_excluir_comentario_pede_confirmacao_e_permite_comentar_de_novo(self):
        self.salvar(status=ItemBacklog.ASSISTIDO, nota="3", comentario="Vou apagar")
        url = reverse("filme-comentario-remover", args=[self.filme.pk])
        self.assertContains(self.client.get(url), "Excluir comentário")
        self.client.post(url)
        item = ItemBacklog.objects.get(usuario=self.ana)
        self.assertEqual((item.comentario, item.comentado_em, item.nota), ("", None, 3))
        self.salvar(status=ItemBacklog.ASSISTIDO, nota="3", comentario="Comentei de novo")
        self.assertEqual(ItemBacklog.objects.get(usuario=self.ana).comentario, "Comentei de novo")

    def test_so_o_autor_mexe_no_proprio_comentario(self):
        ItemBacklog.objects.create(usuario=self.bruno, filme=self.filme, comentario="Do Bruno", nota=5)
        self.client.post(reverse("filme-comentario-remover", args=[self.filme.pk]))
        self.client.post(reverse("filme-nota-remover", args=[self.filme.pk]))
        item = ItemBacklog.objects.get(usuario=self.bruno)
        self.assertEqual((item.comentario, item.nota), ("Do Bruno", 5))
