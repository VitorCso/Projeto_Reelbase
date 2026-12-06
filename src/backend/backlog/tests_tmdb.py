import io
import json
import socket
from unittest import mock
from urllib.error import HTTPError, URLError

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from tmdb import client

from .models import Categoria, Filme, TipoCategoria

Usuario = get_user_model()

BUSCA = {
    "page": 1, "total_pages": 1, "total_results": 2,
    "results": [
        {"id": 666, "title": "Central do Brasil", "release_date": "1998-04-03", "overview": "Dora e Josué.",
         "poster_path": "/central.jpg", "vote_average": 8.0},
        {"id": 598, "title": "Cidade de Deus", "release_date": "2002-08-30", "overview": "Rio de Janeiro.",
         "poster_path": None, "vote_average": 8.4},
    ],
}
DETALHES = {
    "id": 666, "title": "Central do Brasil", "release_date": "1998-04-03", "overview": "Dora e Josué.",
    "poster_path": "/central.jpg", "runtime": 113, "genres": [{"id": 18, "name": "Drama"}],
}


def resposta(dados, bruto=None):
    corpo = bruto if bruto is not None else json.dumps(dados).encode()
    simulada = mock.MagicMock()
    simulada.__enter__.return_value = io.BytesIO(corpo)
    return simulada


def erro_http(codigo):
    return HTTPError("https://api.themoviedb.org/3", codigo, "erro", {}, None)


@override_settings(TMDB_READ_ACCESS_TOKEN="token-de-teste", TMDB_TIMEOUT=5)
class ClienteTMDBTests(TestCase):
    @mock.patch("tmdb.client.urlopen")
    def test_busca_envia_token_no_cabecalho_e_converte_resultados(self, urlopen):
        urlopen.return_value = resposta(BUSCA)
        resultados, paginas = client.buscar_filmes("central")
        pedido = urlopen.call_args.args[0]
        self.assertEqual(pedido.get_header("Authorization"), "Bearer token-de-teste")
        self.assertIn("query=central", pedido.full_url)
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 5)
        self.assertEqual(paginas, 1)
        self.assertEqual(resultados[0]["ano"], 1998)
        self.assertEqual(resultados[0]["poster_url"], "https://image.tmdb.org/t/p/w342/central.jpg")
        self.assertEqual(resultados[1]["poster_url"], "")

    @mock.patch("tmdb.client.urlopen", side_effect=socket.timeout("lento"))
    def test_timeout_vira_indisponivel(self, _):
        with self.assertRaises(client.TMDBIndisponivel):
            client.buscar_filmes("central")

    @mock.patch("tmdb.client.urlopen", side_effect=URLError("sem rede"))
    def test_falha_de_conexao_vira_indisponivel(self, _):
        with self.assertRaises(client.TMDBIndisponivel):
            client.buscar_filmes("central")

    @mock.patch("tmdb.client.urlopen", side_effect=erro_http(429))
    def test_http_429_vira_limite(self, _):
        with self.assertRaises(client.TMDBLimite):
            client.buscar_filmes("central")

    @mock.patch("tmdb.client.urlopen", side_effect=erro_http(500))
    def test_erro_do_servidor_vira_indisponivel(self, _):
        with self.assertRaises(client.TMDBIndisponivel):
            client.buscar_filmes("central")

    @mock.patch("tmdb.client.urlopen")
    def test_json_invalido_vira_resposta_invalida(self, urlopen):
        urlopen.return_value = resposta(None, bruto=b"<html>erro</html>")
        with self.assertRaises(client.TMDBRespostaInvalida):
            client.buscar_filmes("central")

    @mock.patch("tmdb.client.urlopen")
    def test_json_sem_campos_esperados_vira_resposta_invalida(self, urlopen):
        urlopen.return_value = resposta({"results": [{"sem": "id"}]})
        with self.assertRaises(client.TMDBRespostaInvalida):
            client.buscar_filmes("central")

    @mock.patch("tmdb.client.urlopen")
    def test_poster_com_caminho_estranho_e_descartado(self, urlopen):
        dados = {**BUSCA, "results": [{**BUSCA["results"][0], "poster_path": "/../../x.jpg?a=b"}]}
        urlopen.return_value = resposta(dados)
        self.assertEqual(client.buscar_filmes("central")[0][0]["poster_url"], "")

    @override_settings(TMDB_READ_ACCESS_TOKEN="")
    @mock.patch("tmdb.client.urlopen")
    def test_sem_token_nao_chama_a_api(self, urlopen):
        with self.assertRaises(client.TMDBNaoConfigurado):
            client.buscar_filmes("central")
        urlopen.assert_not_called()


@override_settings(TMDB_READ_ACCESS_TOKEN="token-de-teste", TMDB_TIMEOUT=5)
class DescobrirEImportarTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana = Usuario.objects.create_user("ana")
        cls.bruno = Usuario.objects.create_user("bruno")

    def setUp(self):
        self.client.force_login(self.ana)

    def importar(self, tmdb_id=666):
        return self.client.post(reverse("filme-importar"), {"tmdb_id": tmdb_id})

    def test_visitante_e_redirecionado(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("descobrir"), {"q": "central"}).status_code, 302)

    @mock.patch("tmdb.client.urlopen")
    def test_busca_mostra_resultados_e_marca_o_que_ja_esta_no_catalogo(self, urlopen):
        urlopen.return_value = resposta(BUSCA)
        filme = Filme.objects.create(titulo="Cidade de Deus", ano_lancamento=2002, tmdb_id=598)
        resposta_pagina = self.client.get(reverse("descobrir"), {"q": "brasil"})
        self.assertContains(resposta_pagina, "Central do Brasil")
        self.assertContains(resposta_pagina, "Adicionar ao catálogo")
        self.assertContains(resposta_pagina, reverse("filme-detalhe", args=[filme.pk]))

    @mock.patch("tmdb.client.urlopen", side_effect=socket.timeout("lento"))
    def test_busca_mostra_mensagem_quando_o_tmdb_falha(self, _):
        resposta_pagina = self.client.get(reverse("descobrir"), {"q": "central"})
        self.assertEqual(resposta_pagina.status_code, 200)
        self.assertContains(resposta_pagina, "não respondeu a tempo")

    @mock.patch("tmdb.client.urlopen")
    def test_importa_filme_com_genero_e_abre_a_pagina_dele(self, urlopen):
        urlopen.return_value = resposta(DETALHES)
        resposta_post = self.importar()
        filme = Filme.objects.get(tmdb_id=666)
        self.assertRedirects(resposta_post, reverse("filme-detalhe", args=[filme.pk]))
        self.assertEqual((filme.titulo, filme.ano_lancamento, filme.duracao), ("Central do Brasil", 1998, 113))
        self.assertEqual(filme.imagem_url, "https://image.tmdb.org/t/p/w342/central.jpg")
        self.assertEqual([g.nome for g in filme.generos.all()], ["Drama"])

    @mock.patch("tmdb.client.urlopen")
    def test_reimportar_o_mesmo_filme_nao_duplica_nem_chama_a_api(self, urlopen):
        urlopen.return_value = resposta(DETALHES)
        self.importar()
        self.client.force_login(self.bruno)
        self.importar()
        self.assertEqual(Filme.objects.filter(tmdb_id=666).count(), 1)
        self.assertEqual(urlopen.call_count, 1)

    @mock.patch("tmdb.client.urlopen")
    def test_liga_ao_filme_manual_de_mesmo_titulo_e_ano(self, urlopen):
        urlopen.return_value = resposta(DETALHES)
        from .descobrir import chave_cadastro
        manual = Filme.objects.create(titulo="Central do Brasil", ano_lancamento=1998,
                                      chave_cadastro=chave_cadastro("Central do Brasil", 1998))
        self.importar()
        manual.refresh_from_db()
        self.assertEqual(Filme.objects.count(), 1)
        self.assertEqual(manual.tmdb_id, 666)

    @mock.patch("tmdb.client.urlopen")
    def test_reaproveita_genero_existente(self, urlopen):
        urlopen.return_value = resposta(DETALHES)
        tipo = TipoCategoria.objects.get(nome=TipoCategoria.GENERO)
        drama = Categoria.objects.create(tipo=tipo, nome="drama")
        self.importar()
        self.assertEqual(list(Filme.objects.get(tmdb_id=666).generos.all()), [drama])
        self.assertEqual(Categoria.objects.filter(nome__iexact="drama").count(), 1)

    @mock.patch("tmdb.client.urlopen", side_effect=erro_http(429))
    def test_importacao_com_limite_mostra_mensagem_e_nao_grava(self, _):
        resposta_post = self.importar()
        self.assertRedirects(resposta_post, reverse("descobrir"))
        self.assertFalse(Filme.objects.exists())

    def test_importacao_com_id_invalido(self):
        self.assertRedirects(self.importar("abc"), reverse("descobrir"))
