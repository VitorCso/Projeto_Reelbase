from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Filme, ItemBacklog, Lista

Usuario = get_user_model()


class ListasTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana = Usuario.objects.create_user("ana")
        cls.bruno = Usuario.objects.create_user("bruno")
        cls.filme = Filme.objects.create(titulo="Central do Brasil", ano_lancamento=1998)
        cls.outro = Filme.objects.create(titulo="Cidade de Deus", ano_lancamento=2002)

    def setUp(self):
        self.client.force_login(self.ana)

    def criar(self, nome, descricao=""):
        return self.client.post(reverse("minhas-listas"), {"nome": nome, "descricao": descricao})

    # UC11
    def test_cria_lista_vazia_do_usuario(self):
        resposta = self.criar("Maratona de terror", "Para outubro")
        lista = Lista.objects.get(usuario=self.ana)
        self.assertRedirects(resposta, reverse("lista-detalhe", args=[lista.pk]))
        self.assertEqual((lista.nome, lista.descricao, lista.filmes.count()), ("Maratona de terror", "Para outubro", 0))

    def test_recusa_nome_vazio_repetido_ou_longo(self):
        self.criar("Favoritos")
        self.assertEqual(self.criar("").status_code, 400)
        self.assertEqual(self.criar("favoritos").status_code, 400)
        self.assertEqual(self.criar("x" * 61).status_code, 400)
        self.assertEqual(Lista.objects.filter(usuario=self.ana).count(), 1)

    def test_outra_conta_pode_usar_o_mesmo_nome(self):
        Lista.objects.create(usuario=self.bruno, nome="Favoritos")
        self.criar("Favoritos")
        self.assertEqual(Lista.objects.filter(nome="Favoritos").count(), 2)

    def test_minhas_listas_mostra_so_as_do_usuario(self):
        Lista.objects.create(usuario=self.ana, nome="Da Ana")
        Lista.objects.create(usuario=self.bruno, nome="Do Bruno")
        resposta = self.client.get(reverse("minhas-listas"))
        self.assertContains(resposta, "Da Ana")
        self.assertNotContains(resposta, "Do Bruno")

    def test_lista_de_outra_conta_responde_404(self):
        lista = Lista.objects.create(usuario=self.bruno, nome="Privada")
        self.assertEqual(self.client.get(reverse("lista-detalhe", args=[lista.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("lista-excluir", args=[lista.pk])).status_code, 404)
        self.assertTrue(Lista.objects.filter(pk=lista.pk).exists())

    # UC12
    def test_excluir_pede_confirmacao_e_preserva_o_backlog(self):
        lista = Lista.objects.create(usuario=self.ana, nome="Favoritos")
        lista.filmes.add(self.filme)
        ItemBacklog.objects.create(usuario=self.ana, filme=self.filme, status=ItemBacklog.ASSISTIDO, nota=4)
        confirmacao = self.client.get(reverse("lista-excluir", args=[lista.pk]))
        self.assertContains(confirmacao, "1 filme")
        self.assertRedirects(self.client.post(reverse("lista-excluir", args=[lista.pk])), reverse("minhas-listas"))
        self.assertFalse(Lista.objects.filter(pk=lista.pk).exists())
        self.assertTrue(Filme.objects.filter(pk=self.filme.pk).exists())
        self.assertEqual(ItemBacklog.objects.get(usuario=self.ana).nota, 4)

    # UC13
    def test_adiciona_filme_a_varias_listas_sem_duplicar(self):
        favoritos = Lista.objects.create(usuario=self.ana, nome="Favoritos")
        fim_de_semana = Lista.objects.create(usuario=self.ana, nome="Fim de semana")
        favoritos.filmes.add(self.filme)
        url = reverse("filme-adicionar-listas", args=[self.filme.pk])
        resposta = self.client.post(url, {"listas": [favoritos.pk, fim_de_semana.pk]}, follow=True)
        self.assertContains(resposta, "já estava em: Favoritos")
        self.assertEqual(favoritos.filmes.filter(pk=self.filme.pk).count(), 1)
        self.assertTrue(fim_de_semana.filmes.filter(pk=self.filme.pk).exists())

    def test_nao_adiciona_em_lista_de_outra_conta(self):
        alheia = Lista.objects.create(usuario=self.bruno, nome="Do Bruno")
        self.client.post(reverse("filme-adicionar-listas", args=[self.filme.pk]), {"listas": [alheia.pk]})
        self.assertFalse(alheia.filmes.exists())

    def test_pagina_do_filme_oferece_criar_lista_quando_nao_ha_nenhuma(self):
        resposta = self.client.get(reverse("filme-detalhe", args=[self.filme.pk]))
        self.assertContains(resposta, "Criar uma lista")

    # UC14
    def test_remover_da_lista_pede_confirmacao_e_preserva_a_avaliacao(self):
        lista = Lista.objects.create(usuario=self.ana, nome="Favoritos")
        lista.filmes.add(self.filme, self.outro)
        ItemBacklog.objects.create(usuario=self.ana, filme=self.filme, status=ItemBacklog.ASSISTIDO, nota=5,
                                   comentario="Clássico")
        url = reverse("lista-remover-filme", args=[lista.pk, self.filme.pk])
        self.assertContains(self.client.get(url), "Remover da lista")
        self.assertRedirects(self.client.post(url), reverse("lista-detalhe", args=[lista.pk]))
        self.assertEqual(list(lista.filmes.all()), [self.outro])
        item = ItemBacklog.objects.get(usuario=self.ana, filme=self.filme)
        self.assertEqual((item.nota, item.comentario), (5, "Clássico"))


class RemoverFilmeDoCatalogoTests(TestCase):
    """UC07"""

    @classmethod
    def setUpTestData(cls):
        cls.ana = Usuario.objects.create_user("ana")
        cls.admin = Usuario.objects.create_superuser("equipe")
        cls.filme = Filme.objects.create(titulo="Central do Brasil", ano_lancamento=1998)
        ItemBacklog.objects.create(usuario=cls.ana, filme=cls.filme, status=ItemBacklog.ASSISTIDO, nota=5)
        Lista.objects.create(usuario=cls.ana, nome="Favoritos").filmes.add(cls.filme)

    def test_usuario_comum_nao_remove(self):
        self.client.force_login(self.ana)
        self.assertEqual(self.client.post(reverse("filme-remover", args=[self.filme.pk])).status_code, 403)
        self.assertTrue(Filme.objects.filter(pk=self.filme.pk).exists())

    def test_admin_ve_quantos_registros_serao_removidos(self):
        self.client.force_login(self.admin)
        resposta = self.client.get(reverse("filme-remover", args=[self.filme.pk]))
        self.assertContains(resposta, "1 registro de backlog")
        self.assertContains(resposta, "1 vínculo com listas")

    def test_admin_remove_filme_e_vinculos(self):
        self.client.force_login(self.admin)
        resposta = self.client.post(reverse("filme-remover", args=[self.filme.pk]))
        self.assertRedirects(resposta, reverse("catalogo"))
        self.assertFalse(Filme.objects.filter(pk=self.filme.pk).exists())
        self.assertFalse(ItemBacklog.objects.exists())
        self.assertFalse(Lista.objects.get(nome="Favoritos").filmes.exists())
