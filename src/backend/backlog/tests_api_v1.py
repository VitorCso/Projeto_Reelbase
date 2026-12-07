from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from rest_framework.throttling import AnonRateThrottle

from .models import Categoria, Filme, ItemBacklog, Lista, TipoCategoria


class ApiV1Base(APITestCase):
    def setUp(self):
        cache.clear()
        usuarios = get_user_model().objects
        self.ana = usuarios.create_user(username="ana", email="ana@example.com", password="Senha!12345")
        self.bruno = usuarios.create_user(username="bruno", email="bruno@example.com", password="Senha!12345")
        tipo, _ = TipoCategoria.objects.get_or_create(nome=TipoCategoria.GENERO)
        self.drama = Categoria.objects.create(nome="Drama", tipo=tipo)
        self.comedia = Categoria.objects.create(nome="Comédia", tipo=tipo)
        self.central = Filme.objects.create(titulo="Central do Brasil", ano_lancamento=1998, duracao=113)
        self.central.generos.add(self.drama)
        self.auto = Filme.objects.create(titulo="O Auto da Compadecida", ano_lancamento=2000)
        self.auto.generos.add(self.comedia)
        self.cidade = Filme.objects.create(titulo="Cidade de Deus", ano_lancamento=2002, poster_tmdb="https://image.tmdb.org/t/p/w342/x.jpg")
        self.cidade.generos.add(self.drama)
        ItemBacklog.objects.create(usuario=self.ana, filme=self.central, status="Assistido", nota=5)
        ItemBacklog.objects.create(usuario=self.bruno, filme=self.central, status="Assistido", nota=4)
        ItemBacklog.objects.create(usuario=self.bruno, filme=self.auto, status="Assistido", nota=2)


class CatalogoPublicoTests(ApiV1Base):
    def titulos(self, resposta):
        return [filme["titulo"] for filme in resposta.data["results"]]

    def test_lista_sem_login_paginada_e_em_ordem(self):
        resposta = self.client.get("/api/v1/filmes/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["count"], 3)
        self.assertEqual(self.titulos(resposta), ["Central do Brasil", "Cidade de Deus", "O Auto da Compadecida"])
        filme = resposta.data["results"][0]
        self.assertEqual(filme["generos"], ["Drama"])
        self.assertEqual(filme["nota_media"], 4.5)
        self.assertIsNone(filme["imagem_url"])
        self.assertEqual(resposta.data["results"][1]["imagem_url"], "https://image.tmdb.org/t/p/w342/x.jpg")

    def test_filtros(self):
        self.assertEqual(self.titulos(self.client.get("/api/v1/filmes/", {"q": "cidade"})), ["Cidade de Deus"])
        self.assertEqual(
            self.titulos(self.client.get("/api/v1/filmes/", {"genero": self.drama.pk})),
            ["Central do Brasil", "Cidade de Deus"],
        )
        self.assertEqual(self.titulos(self.client.get("/api/v1/filmes/", {"ano": 2000})), ["O Auto da Compadecida"])
        self.assertEqual(self.titulos(self.client.get("/api/v1/filmes/", {"avaliacao": "4"})), ["Central do Brasil"])

    def test_filtro_invalido_devolve_400(self):
        resposta = self.client.get("/api/v1/filmes/", {"ano": "abc"})
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("ano", resposta.data)
        resposta = self.client.get("/api/v1/filmes/", {"genero": 9999})
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_paginacao(self):
        resposta = self.client.get("/api/v1/filmes/", {"page_size": 2})
        self.assertEqual(len(resposta.data["results"]), 2)
        self.assertIsNotNone(resposta.data["next"])
        resposta = self.client.get("/api/v1/filmes/", {"page_size": 2, "page": 2})
        self.assertEqual(self.titulos(resposta), ["O Auto da Compadecida"])
        self.assertEqual(self.client.get("/api/v1/filmes/", {"page": 9}).status_code, status.HTTP_404_NOT_FOUND)

    def test_detalhe_e_404(self):
        resposta = self.client.get(f"/api/v1/filmes/{self.central.pk}/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["titulo"], "Central do Brasil")
        self.assertEqual(self.client.get("/api/v1/filmes/9999/").status_code, status.HTTP_404_NOT_FOUND)

    def test_generos(self):
        resposta = self.client.get("/api/v1/generos/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual([g["nome"] for g in resposta.data], ["Comédia", "Drama"])

    def test_pagina_do_catalogo_continua_filtrando(self):
        self.client.force_login(self.ana)
        resposta = self.client.get("/filmes/", {"q": "auto"})
        self.assertContains(resposta, "O Auto da Compadecida")
        self.assertNotContains(resposta, "Cidade de Deus")


class TokenTests(ApiV1Base):
    def test_token_por_usuario_e_por_email(self):
        por_usuario = self.client.post("/api/v1/token/", {"username": "ana", "password": "Senha!12345"}, format="json")
        self.assertEqual(por_usuario.status_code, status.HTTP_200_OK)
        por_email = self.client.post("/api/v1/token/", {"username": "ANA@example.com", "password": "Senha!12345"}, format="json")
        self.assertEqual(por_email.data["token"], por_usuario.data["token"])
        self.assertEqual(Token.objects.get(user=self.ana).key, por_usuario.data["token"])

    def test_credencial_errada_e_campos_faltando(self):
        resposta = self.client.post("/api/v1/token/", {"username": "ana", "password": "errada"}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(resposta.data["detail"], "Usuário ou senha inválidos.")
        resposta = self.client.post("/api/v1/token/", {}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", resposta.data)

    def test_backlog_com_token_e_sem_credencial(self):
        self.assertEqual(self.client.get("/api/v1/backlog/").status_code, status.HTTP_401_UNAUTHORIZED)
        token = Token.objects.create(user=self.ana)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        resposta = self.client.get("/api/v1/backlog/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["count"], 1)
        self.client.credentials(HTTP_AUTHORIZATION="Token invalido")
        self.assertEqual(self.client.get("/api/v1/backlog/").status_code, status.HTTP_401_UNAUTHORIZED)


class BacklogV1Tests(ApiV1Base):
    def setUp(self):
        super().setUp()
        self.client.force_authenticate(self.ana)

    def test_crud_e_isolamento(self):
        criado = self.client.post("/api/v1/backlog/", {"filme": self.auto.pk, "status": "Quero assistir"}, format="json")
        self.assertEqual(criado.status_code, status.HTTP_201_CREATED)
        item_id = criado.data["id"]
        alterado = self.client.patch(f"/api/v1/backlog/{item_id}/", {"status": "Assistido", "nota": 4}, format="json")
        self.assertEqual(alterado.status_code, status.HTTP_200_OK)
        self.assertEqual(alterado.data["nota"], 4)
        item_do_bruno = ItemBacklog.objects.get(usuario=self.bruno, filme=self.auto)
        self.assertEqual(self.client.get(f"/api/v1/backlog/{item_do_bruno.pk}/").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.delete(f"/api/v1/backlog/{item_id}/").status_code, status.HTTP_204_NO_CONTENT)

    def test_filtro_por_status(self):
        ItemBacklog.objects.create(usuario=self.ana, filme=self.cidade, status="Quero assistir")
        resposta = self.client.get("/api/v1/backlog/", {"status": "Quero assistir"})
        self.assertEqual([item["filme"] for item in resposta.data["results"]], [self.cidade.pk])
        self.assertEqual(self.client.get("/api/v1/backlog/", {"status": "Visto"}).status_code, status.HTTP_400_BAD_REQUEST)

    def test_trocar_filme_para_um_ja_existente_devolve_400_e_nao_500(self):
        outro = ItemBacklog.objects.create(usuario=self.ana, filme=self.cidade)
        item = ItemBacklog.objects.get(usuario=self.ana, filme=self.central)
        for rota in (f"/api/v1/backlog/{item.pk}/", f"/api/backlog/{item.pk}/"):
            resposta = self.client.patch(rota, {"filme": outro.filme_id}, format="json")
            self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("filme", resposta.data)
        item.refresh_from_db()
        self.assertEqual(item.filme, self.central)

    def test_mesmo_filme_no_patch_e_aceito(self):
        item = ItemBacklog.objects.get(usuario=self.ana, filme=self.central)
        resposta = self.client.patch(f"/api/v1/backlog/{item.pk}/", {"filme": self.central.pk, "nota": 3}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)

    def test_relatorio_json(self):
        resposta = self.client.get("/api/v1/relatorio/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["total"], 1)
        self.assertEqual(resposta.data["totais_por_status"]["Assistido"], 1)
        self.assertEqual(resposta.data["nota_media"], 5.0)
        self.assertEqual(resposta.data["filmes"][0]["titulo"], "Central do Brasil")

    def test_relatorio_csv_na_v1(self):
        resposta = self.client.get("/api/v1/relatorio/csv/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertIn("text/csv", resposta["Content-Type"])

    def test_listas_proprias(self):
        Lista.objects.create(usuario=self.ana, nome="Favoritos").filmes.add(self.central)
        Lista.objects.create(usuario=self.bruno, nome="Do Bruno")
        resposta = self.client.get("/api/v1/listas/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual([(l["nome"], l["filmes"]) for l in resposta.data], [("Favoritos", [self.central.pk])])


class DocumentacaoELimiteTests(ApiV1Base):
    def test_schema_e_swagger_publicos(self):
        schema = self.client.get("/api/schema/")
        self.assertEqual(schema.status_code, status.HTTP_200_OK)
        conteudo = schema.content.decode()
        self.assertIn("/api/v1/filmes/", conteudo)
        self.assertNotIn("/api/backlog/", conteudo)
        self.assertEqual(self.client.get("/api/docs/").status_code, status.HTTP_200_OK)

    def test_limite_de_requisicoes_devolve_429(self):
        with mock.patch.object(AnonRateThrottle, "THROTTLE_RATES", {"anon": "2/min", "user": "600/min"}):
            codigos = [self.client.get("/api/v1/generos/").status_code for _ in range(3)]
        self.assertEqual(codigos, [200, 200, 429])
