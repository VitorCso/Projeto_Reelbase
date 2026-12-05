import csv
import io

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Filme, ItemBacklog, Lista


class BacklogApiTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="ana", password="senha")
        self.other_user = get_user_model().objects.create_user(username="bia", password="senha")
        self.filme = Filme.objects.create(titulo="Filme de teste", ano_lancamento=2026)
        self.lista = Lista.objects.create(usuario=self.user, nome="Favoritos")
        self.outra_lista = Lista.objects.create(usuario=self.user, nome="Fim de semana")
        self.lista_de_outra_conta = Lista.objects.create(usuario=self.other_user, nome="Privada")
        self.client.force_authenticate(self.user)

    def test_cria_consulta_e_altera_status(self):
        response = self.client.post("/api/backlog/", {"filme": self.filme.id, "status": "Quero assistir"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        item = ItemBacklog.objects.get()
        self.assertEqual(item.status, "Quero assistir")
        self.assertIsNotNone(item.status_atualizado_em)
        response = self.client.get("/api/backlog/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        response = self.client.patch(f"/api/backlog/{item.id}/", {"status": "Assistido"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "Assistido")

    def test_remove_status_preserva_nota_e_comentario(self):
        item = ItemBacklog.objects.create(usuario=self.user, filme=self.filme, status="Assistido", nota=9, comentario="Ótimo")
        response = self.client.patch(f"/api/backlog/{item.id}/", {"status": None}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        item.refresh_from_db()
        self.assertIsNone(item.status)
        self.assertEqual(item.nota, 9)
        self.assertEqual(item.comentario, "Ótimo")

    def test_nao_permite_registro_de_outro_usuario(self):
        item = ItemBacklog.objects.create(usuario=self.other_user, filme=self.filme, status="Assistido")
        self.assertEqual(self.client.get("/api/backlog/").data, [])
        response = self.client.patch(f"/api/backlog/{item.id}/", {"status": "Abandonado"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_impede_duplicidade_por_usuario_e_filme(self):
        self.client.post("/api/backlog/", {"filme": self.filme.id, "status": "Assistido"}, format="json")
        response = self.client.post("/api/backlog/", {"filme": self.filme.id, "status": "Abandonado"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_exporta_csv_com_resumo_e_filmes_do_usuario(self):
        ItemBacklog.objects.create(usuario=self.user, filme=self.filme, status="Assistido", nota=8, comentario="Bom")
        response = self.client.get("/api/relatorios/exportar/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "text/csv; charset=utf-8")
        self.assertIn("attachment; filename=\"relatorio-backlog.csv\"", response["Content-Disposition"])
        rows = list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))
        resumo = {row["status"]: row for row in rows if row["tipo"] == "resumo"}
        self.assertEqual(resumo["Assistido"]["total"], "1")
        self.assertEqual(resumo["Total"]["total_comentarios"], "1")
        self.assertEqual([row["titulo"] for row in rows if row["tipo"] == "filme"], ["Filme de teste"])

    def test_exporta_relatorio_vazio_com_totais_zerados(self):
        response = self.client.get("/api/relatorios/exportar/")
        rows = list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"))))
        resumo = {row["status"]: row for row in rows if row["tipo"] == "resumo"}
        self.assertEqual(resumo["Total"]["total"], "0")
        self.assertEqual(resumo["Total"]["nota_media"], "")
        self.assertEqual(resumo["Total"]["total_comentarios"], "0")
        self.assertFalse([row for row in rows if row["tipo"] == "filme"])

    def test_exportacao_isola_dados_de_outra_conta(self):
        outro_filme = Filme.objects.create(titulo="Filme de outra conta")
        ItemBacklog.objects.create(usuario=self.other_user, filme=outro_filme, status="Assistido", nota=10, comentario="Privado")
        response = self.client.get("/api/relatorios/exportar/")
        csv_text = response.content.decode("utf-8-sig")
        self.assertNotIn("Filme de outra conta", csv_text)
        self.assertNotIn("Filme de teste", csv_text)

    def test_vincula_filme_a_multiplas_listas_sem_duplicar(self):
        response = self.client.post(
            f"/api/filmes/{self.filme.id}/listas/",
            {"lista_ids": [self.lista.id, self.outra_lista.id]},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(set(self.filme.listas.values_list("id", flat=True)), {self.lista.id, self.outra_lista.id})
        response = self.client.post(
            f"/api/filmes/{self.filme.id}/listas/",
            {"lista_ids": [self.lista.id, self.lista.id]},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.filme.listas.count(), 2)

    def test_rejeita_lista_de_outra_conta_sem_alterar_vinculos(self):
        self.lista.filmes.add(self.filme)
        response = self.client.post(
            f"/api/filmes/{self.filme.id}/listas/",
            {"lista_ids": [self.outra_lista.id, self.lista_de_outra_conta.id]},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(list(self.filme.listas.values_list("id", flat=True)), [self.lista.id])

    def test_rejeita_id_invalido_sem_alterar_vinculos(self):
        response = self.client.post(
            f"/api/filmes/{self.filme.id}/listas/",
            {"lista_ids": [self.lista.id, "inválido"]},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(self.filme.listas.exists())

    def test_rejeita_filme_sem_id_inteiro(self):
        response = self.client.post(
            f"/api/listas/{self.lista.id}/filmes/", {"filme": "inválido"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(self.lista.filmes.exists())

    def test_remove_vinculo_preserva_filme_outras_listas_e_backlog(self):
        self.lista.filmes.add(self.filme)
        self.outra_lista.filmes.add(self.filme)
        item = ItemBacklog.objects.create(usuario=self.user, filme=self.filme, status="Assistido", nota=9, comentario="Excelente")
        response = self.client.delete(f"/api/listas/{self.lista.id}/filmes/{self.filme.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(self.lista.filmes.filter(pk=self.filme.id).exists())
        self.assertTrue(self.outra_lista.filmes.filter(pk=self.filme.id).exists())
        self.assertTrue(Filme.objects.filter(pk=self.filme.id).exists())
        item.refresh_from_db()
        self.assertEqual((item.status, item.nota, item.comentario), ("Assistido", 9, "Excelente"))
