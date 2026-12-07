from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Filme, ItemBacklog, Lista


class InterfaceTests(TestCase):
    def setUp(self):
        self.usuario = get_user_model().objects.create_user(username="ana", password="Senha!12345")
        self.filme = Filme.objects.create(
            titulo="Os Vingadores", ano_lancamento=2012,
            poster_tmdb="https://image.tmdb.org/t/p/w342/vingadores.jpg",
        )
        self.client.force_login(self.usuario)

    def test_pagina_do_filme_tem_status_segmentado_e_estrelas(self):
        ItemBacklog.objects.create(usuario=self.usuario, filme=self.filme, status="Assistido", nota=4)
        resposta = self.client.get(reverse("filme-detalhe", args=[self.filme.pk]))
        self.assertContains(resposta, 'class="status-list"')
        self.assertContains(resposta, 'class="nota-list"')
        self.assertEqual(resposta.content.decode().count('name="nota"'), 6)
        self.assertContains(resposta, "Sem nota")
        self.assertContains(resposta, "4 de 5")
        self.assertContains(resposta, "Sua nota: <strong>4 de 5</strong>")

    def test_salvar_nota_pelas_estrelas(self):
        resposta = self.client.post(
            reverse("filme-backlog-salvar", args=[self.filme.pk]),
            {"status": "Assistido", "nota": "3", "comentario": ""},
        )
        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(ItemBacklog.objects.get(usuario=self.usuario).nota, 3)

    def test_inicio_mostra_filmes_com_poster_do_tmdb(self):
        self.client.logout()
        resposta = self.client.get(reverse("inicio"))
        self.assertContains(resposta, "https://image.tmdb.org/t/p/w342/vingadores.jpg")

    def test_listas_mostram_miniaturas(self):
        lista = Lista.objects.create(usuario=self.usuario, nome="Favoritos")
        lista.filmes.add(self.filme)
        Lista.objects.create(usuario=self.usuario, nome="Vazia")
        resposta = self.client.get(reverse("minhas-listas"))
        self.assertContains(resposta, 'class="lista-capas"', count=2)
        self.assertContains(resposta, "https://image.tmdb.org/t/p/w342/vingadores.jpg")
        self.assertContains(resposta, "Lista vazia")

    def test_rodape_com_atribuicao_do_tmdb_e_link_da_api(self):
        for nome in ("inicio", "catalogo", "relatorio"):
            resposta = self.client.get(reverse(nome))
            self.assertContains(resposta, "Este produto usa a API do TMDB, mas não é endossado nem certificado pelo TMDB.")
            self.assertContains(resposta, 'href="/api/docs/"')
