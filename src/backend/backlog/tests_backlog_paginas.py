from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .models import Filme, ItemBacklog

Usuario = get_user_model()


class BacklogPaginasTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana = Usuario.objects.create_user("ana")
        cls.bruno = Usuario.objects.create_user("bruno")
        cls.filme = Filme.objects.create(titulo="Central do Brasil", ano_lancamento=1998)
        cls.outro_filme = Filme.objects.create(titulo="Cidade de Deus", ano_lancamento=2002)

    def setUp(self):
        self.client.force_login(self.ana)

    def salvar(self, filme=None, **dados):
        filme = filme or self.filme
        return self.client.post(reverse("filme-backlog-salvar", args=[filme.pk]), dados)

    def test_visitante_e_redirecionado_para_login(self):
        self.client.logout()
        url = reverse("filme-backlog-salvar", args=[self.filme.pk])
        resposta = self.client.post(url, {"status": ItemBacklog.QUERO_ASSISTIR})
        self.assertRedirects(resposta, f"{reverse('contas:entrar')}?next={url}")
        self.assertFalse(ItemBacklog.objects.exists())

    def test_pagina_do_filme_mostra_formulario_do_backlog(self):
        resposta = self.client.get(reverse("filme-detalhe", args=[self.filme.pk]))
        self.assertContains(resposta, "Adicionar ao backlog")

    def test_adiciona_filme_ao_backlog(self):
        resposta = self.salvar(status=ItemBacklog.QUERO_ASSISTIR, nota="", comentario="")
        self.assertRedirects(resposta, reverse("filme-detalhe", args=[self.filme.pk]))
        item = ItemBacklog.objects.get(usuario=self.ana, filme=self.filme)
        self.assertEqual((item.status, item.nota, item.comentario), (ItemBacklog.QUERO_ASSISTIR, None, ""))

    def test_altera_status_nota_e_comentario_sem_duplicar(self):
        self.salvar(status=ItemBacklog.QUERO_ASSISTIR)
        self.salvar(status=ItemBacklog.ASSISTIDO, nota="4", comentario="Muito bom")
        self.assertEqual(ItemBacklog.objects.filter(usuario=self.ana).count(), 1)
        item = ItemBacklog.objects.get(usuario=self.ana)
        self.assertEqual((item.status, item.nota, item.comentario), (ItemBacklog.ASSISTIDO, 4, "Muito bom"))

    def test_limpar_status_preserva_nota_e_comentario(self):
        self.salvar(status=ItemBacklog.ASSISTIDO, nota="5", comentario="Clássico")
        self.salvar(status="", nota="5", comentario="Clássico")
        item = ItemBacklog.objects.get(usuario=self.ana)
        self.assertEqual((item.status, item.nota, item.comentario), (None, 5, "Clássico"))

    def test_recusa_nota_fora_de_1_a_5(self):
        resposta = self.salvar(status=ItemBacklog.ASSISTIDO, nota="6")
        self.assertEqual(resposta.status_code, 400)
        self.assertFalse(ItemBacklog.objects.exists())

    def test_recusa_comentario_acima_de_1000_caracteres(self):
        resposta = self.salvar(status=ItemBacklog.ASSISTIDO, comentario="x" * 1001)
        self.assertEqual(resposta.status_code, 400)
        self.assertFalse(ItemBacklog.objects.exists())

    def test_remove_do_backlog_sem_afetar_outra_conta(self):
        ItemBacklog.objects.create(usuario=self.ana, filme=self.filme, status=ItemBacklog.ASSISTIDO)
        ItemBacklog.objects.create(usuario=self.bruno, filme=self.filme, status=ItemBacklog.QUERO_ASSISTIR)
        resposta = self.client.post(reverse("filme-backlog-remover", args=[self.filme.pk]))
        self.assertRedirects(resposta, reverse("filme-detalhe", args=[self.filme.pk]))
        self.assertFalse(ItemBacklog.objects.filter(usuario=self.ana).exists())
        self.assertTrue(ItemBacklog.objects.filter(usuario=self.bruno).exists())

    def test_cenario_da_banca_duas_contas_no_mesmo_filme(self):
        self.salvar(status=ItemBacklog.ASSISTIDO, nota="4", comentario="Gostei")
        self.client.force_login(self.bruno)
        self.salvar(status=ItemBacklog.QUERO_ASSISTIR)
        ana = ItemBacklog.objects.get(usuario=self.ana, filme=self.filme)
        bruno = ItemBacklog.objects.get(usuario=self.bruno, filme=self.filme)
        self.assertEqual((ana.status, ana.nota, ana.comentario), (ItemBacklog.ASSISTIDO, 4, "Gostei"))
        self.assertEqual((bruno.status, bruno.nota, bruno.comentario), (ItemBacklog.QUERO_ASSISTIR, None, ""))

    def test_meu_backlog_lista_so_os_itens_do_usuario(self):
        ItemBacklog.objects.create(usuario=self.ana, filme=self.filme, status=ItemBacklog.ASSISTIDO)
        ItemBacklog.objects.create(usuario=self.bruno, filme=self.outro_filme, status=ItemBacklog.ASSISTIDO)
        resposta = self.client.get(reverse("meu-backlog"))
        self.assertContains(resposta, "Central do Brasil")
        self.assertNotContains(resposta, "Cidade de Deus")

    def test_meu_backlog_filtra_por_status(self):
        ItemBacklog.objects.create(usuario=self.ana, filme=self.filme, status=ItemBacklog.ASSISTIDO)
        ItemBacklog.objects.create(usuario=self.ana, filme=self.outro_filme, status=ItemBacklog.ABANDONADO)
        resposta = self.client.get(reverse("meu-backlog"), {"status": ItemBacklog.ABANDONADO})
        self.assertContains(resposta, "Cidade de Deus")
        self.assertNotContains(resposta, "Central do Brasil")


class BacklogApiRegrasTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana = Usuario.objects.create_user("ana")
        cls.bruno = Usuario.objects.create_user("bruno")
        cls.filme = Filme.objects.create(titulo="Central do Brasil", ano_lancamento=1998)

    def setUp(self):
        self.api = APIClient()
        self.api.force_authenticate(self.ana)

    def test_api_recusa_nota_6(self):
        resposta = self.api.post("/api/backlog/", {"filme": self.filme.pk, "nota": 6}, format="json")
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("nota", resposta.data)

    def test_api_recusa_comentario_acima_de_1000_caracteres(self):
        resposta = self.api.post("/api/backlog/", {"filme": self.filme.pk, "comentario": "x" * 1001}, format="json")
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("comentario", resposta.data)

    def test_api_remove_item_proprio_com_204(self):
        item = ItemBacklog.objects.create(usuario=self.ana, filme=self.filme)
        self.assertEqual(self.api.delete(f"/api/backlog/{item.pk}/").status_code, 204)
        self.assertFalse(ItemBacklog.objects.filter(pk=item.pk).exists())

    def test_api_nao_remove_item_de_outra_conta(self):
        item = ItemBacklog.objects.create(usuario=self.bruno, filme=self.filme)
        self.assertEqual(self.api.delete(f"/api/backlog/{item.pk}/").status_code, 404)
        self.assertTrue(ItemBacklog.objects.filter(pk=item.pk).exists())
