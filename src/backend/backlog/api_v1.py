"""Versão 1 da API pública do Reelbase, documentada em /api/docs/."""

from django.contrib.auth import authenticate
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
    inline_serializer,
)
from rest_framework import generics, serializers, status
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .consultas import filtrar_catalogo
from .forms import CatalogoFiltroForm
from .models import Categoria, ItemBacklog, Lista, TipoCategoria
from .reports import get_report_data
from .serializers import (
    ErroSerializer,
    FilmeSerializer,
    GeneroSerializer,
    ItemBacklogSerializer,
    ListaSerializer,
    RelatorioSerializer,
    TokenEntradaSerializer,
    TokenSaidaSerializer,
    VincularFilmeSerializer,
    VincularListasSerializer,
)
from .views import (
    BacklogDetailView,
    BacklogListCreateView,
    BacklogReportExportView,
    FilmeListasView,
    ListaFilmeDetailView,
    ListaFilmesView,
)


class PaginacaoPadrao(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


ERRO_401 = OpenApiResponse(ErroSerializer, description="Credencial ausente ou inválida.")
ERRO_404 = OpenApiResponse(ErroSerializer, description="Recurso inexistente ou de outro usuário.")
ERRO_429 = OpenApiResponse(ErroSerializer, description="Limite de requisições atingido. Tente de novo em instantes.")
ERRO_400 = OpenApiResponse(
    OpenApiTypes.OBJECT,
    description="Dados inválidos. O corpo traz a lista de erros por campo.",
    examples=[OpenApiExample("Nota fora do intervalo", value={"nota": ["Certifique-se de que este valor seja inferior ou igual a 5."]})],
)

FILME_EXEMPLO = {
    "id": 1,
    "titulo": "Central do Brasil",
    "ano_lancamento": 1998,
    "sinopse": "Uma escrevedora de cartas atravessa o país com um menino em busca do pai dele.",
    "duracao": 113,
    "generos": ["Drama"],
    "imagem_url": "https://image.tmdb.org/t/p/w342/exemplo.jpg",
    "nota_media": 4.5,
    "tmdb_id": 666,
}

STATUS_VALIDOS = [valor for valor, _ in ItemBacklog.STATUS_CHOICES]


# Autenticação ---------------------------------------------------------------

@extend_schema(
    tags=["Autenticação"],
    summary="Obter token de acesso",
    description=(
        "Troca usuário (ou e-mail) e senha por um token. Envie o token nas demais rotas "
        'com o header `Authorization: Token <token>`. O token é o mesmo a cada login até ser revogado no admin.'
    ),
    request=TokenEntradaSerializer,
    responses={
        200: TokenSaidaSerializer,
        400: OpenApiResponse(ErroSerializer, description="Usuário ou senha inválidos."),
        429: ERRO_429,
    },
    examples=[
        OpenApiExample("Login por usuário", value={"username": "demo_ana", "password": "********"}, request_only=True),
        OpenApiExample("Login por e-mail", value={"username": "ana@example.com", "password": "********"}, request_only=True),
        OpenApiExample("Token emitido", value={"token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"}, response_only=True),
    ],
)
class TokenView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        entrada = TokenEntradaSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        usuario = authenticate(
            request._request,
            username=entrada.validated_data["username"],
            password=entrada.validated_data["password"],
        )
        if usuario is None:
            return Response({"detail": "Usuário ou senha inválidos."}, status=status.HTTP_400_BAD_REQUEST)
        token, _ = Token.objects.get_or_create(user=usuario)
        return Response({"token": token.key})


# Catálogo público -----------------------------------------------------------

@extend_schema(
    tags=["Catálogo"],
    summary="Listar gêneros",
    description="Gêneros cadastrados no catálogo. Use o `id` no filtro `genero` de /filmes/. Rota pública.",
    responses={200: GeneroSerializer(many=True), 429: ERRO_429},
)
class GeneroListView(generics.ListAPIView):
    serializer_class = GeneroSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Categoria.objects.filter(tipo__nome=TipoCategoria.GENERO).order_by("nome", "pk")


@extend_schema(
    tags=["Catálogo"],
    summary="Buscar filmes do catálogo",
    description=(
        "Lista os filmes do catálogo com os mesmos filtros da página de catálogo, em ordem alfabética. "
        "Rota pública e paginada (20 por página; até 100 com `page_size`). Filtro inválido devolve 400."
    ),
    parameters=[
        OpenApiParameter("q", str, description="Parte do título, sem diferenciar maiúsculas."),
        OpenApiParameter("genero", int, description="ID do gênero (veja /generos/)."),
        OpenApiParameter("ano", int, description="Ano de lançamento exato."),
        OpenApiParameter("avaliacao", float, description="Nota média mínima (0 a 5)."),
    ],
    responses={
        200: FilmeSerializer(many=True),
        400: OpenApiResponse(
            OpenApiTypes.OBJECT,
            description="Filtro inválido.",
            examples=[OpenApiExample("Ano inválido", value={"ano": ["Informe um número inteiro."]})],
        ),
        404: OpenApiResponse(ErroSerializer, description="Página inexistente."),
        429: ERRO_429,
    },
    examples=[OpenApiExample("Página de resultados", value={
        "count": 1, "next": None, "previous": None, "results": [FILME_EXEMPLO],
    }, response_only=True)],
)
class FilmeListView(generics.ListAPIView):
    serializer_class = FilmeSerializer
    permission_classes = [AllowAny]
    pagination_class = PaginacaoPadrao

    def get_queryset(self):
        filtros = CatalogoFiltroForm(self.request.query_params)
        if not filtros.is_valid():
            raise ValidationError({campo: list(erros) for campo, erros in filtros.errors.items()})
        return filtrar_catalogo(filtros.cleaned_data)


@extend_schema(
    tags=["Catálogo"],
    summary="Detalhar um filme",
    description="Dados de um filme do catálogo. Rota pública.",
    responses={200: FilmeSerializer, 404: ERRO_404, 429: ERRO_429},
    examples=[OpenApiExample("Filme", value=FILME_EXEMPLO, response_only=True)],
)
class FilmeDetailView(generics.RetrieveAPIView):
    serializer_class = FilmeSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return filtrar_catalogo({})


# Backlog do usuário ---------------------------------------------------------

ITEM_EXEMPLO = {
    "id": 10, "filme": 1, "status": "Assistido", "status_atualizado_em": "2026-12-07T10:30:00-03:00",
    "nota": 5, "comentario": "Fotografia linda.",
}


@extend_schema_view(
    get=extend_schema(
        tags=["Backlog"],
        summary="Listar o próprio backlog",
        description="Itens do backlog do usuário autenticado, do mais recente para o mais antigo. Paginado.",
        parameters=[OpenApiParameter("status", str, enum=STATUS_VALIDOS, description="Filtra por status.")],
        responses={200: ItemBacklogSerializer(many=True), 400: ERRO_400, 401: ERRO_401, 429: ERRO_429},
    ),
    post=extend_schema(
        tags=["Backlog"],
        summary="Adicionar filme ao backlog",
        description="Cria um item para o usuário autenticado. Cada filme entra uma vez só no backlog de cada usuário.",
        responses={201: ItemBacklogSerializer, 400: ERRO_400, 401: ERRO_401, 429: ERRO_429},
        examples=[
            OpenApiExample("Novo item", value={"filme": 1, "status": "Quero assistir"}, request_only=True),
            OpenApiExample("Item criado", value=ITEM_EXEMPLO, response_only=True, status_codes=["201"]),
        ],
    ),
)
class BacklogV1ListCreateView(BacklogListCreateView):
    pagination_class = PaginacaoPadrao

    def get_queryset(self):
        itens = super().get_queryset()
        filtro = self.request.query_params.get("status")
        if filtro:
            if filtro not in STATUS_VALIDOS:
                raise ValidationError({"status": [f"Use um destes valores: {', '.join(STATUS_VALIDOS)}."]})
            itens = itens.filter(status=filtro)
        return itens


@extend_schema_view(
    get=extend_schema(tags=["Backlog"], summary="Detalhar item do backlog", responses={200: ItemBacklogSerializer, 401: ERRO_401, 404: ERRO_404}),
    put=extend_schema(tags=["Backlog"], summary="Substituir item do backlog", responses={200: ItemBacklogSerializer, 400: ERRO_400, 401: ERRO_401, 404: ERRO_404}),
    patch=extend_schema(
        tags=["Backlog"],
        summary="Alterar status, nota ou comentário",
        description="Envie só os campos que mudam. O filme de um item não pode ser trocado (400).",
        responses={200: ItemBacklogSerializer, 400: ERRO_400, 401: ERRO_401, 404: ERRO_404},
        examples=[OpenApiExample("Marcar como assistido", value={"status": "Assistido", "nota": 5}, request_only=True)],
    ),
    delete=extend_schema(tags=["Backlog"], summary="Remover item do backlog", responses={204: None, 401: ERRO_401, 404: ERRO_404}),
)
class BacklogV1DetailView(BacklogDetailView):
    pass


@extend_schema(
    tags=["Relatório"],
    summary="Relatório do próprio backlog (JSON)",
    description="Totais por status, nota média, comentários e os filmes do backlog do usuário autenticado.",
    responses={200: RelatorioSerializer, 401: ERRO_401, 429: ERRO_429},
)
class RelatorioView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        dados = get_report_data(request.user)
        media = dados["nota_media"]
        return Response({
            "totais_por_status": dados["totais_por_status"],
            "total": dados["total"],
            "nota_media": None if media is None else round(float(media), 2),
            "total_comentarios": dados["total_comentarios"],
            "filmes": [
                {
                    "filme_id": item.filme_id,
                    "titulo": item.filme.titulo,
                    "ano_lancamento": item.filme.ano_lancamento,
                    "status": item.status,
                    "nota": item.nota,
                    "comentario": item.comentario,
                    "status_atualizado_em": item.status_atualizado_em,
                }
                for item in dados["filmes"]
            ],
        })


@extend_schema(
    tags=["Relatório"],
    summary="Relatório do próprio backlog (CSV)",
    description="Mesmo conteúdo do relatório em JSON, em CSV com BOM UTF-8 para abrir no Excel.",
    responses={(200, "text/csv"): OpenApiTypes.STR, 401: ERRO_401},
)
class RelatorioCsvView(BacklogReportExportView):
    pass


# Listas pessoais ------------------------------------------------------------

@extend_schema(
    tags=["Listas"],
    summary="Listar as próprias listas",
    description="Listas do usuário autenticado, com os IDs dos filmes de cada uma.",
    responses={200: ListaSerializer(many=True), 401: ERRO_401, 429: ERRO_429},
)
class ListaListView(generics.ListAPIView):
    serializer_class = ListaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Lista.objects.filter(usuario=self.request.user).prefetch_related("filmes")


@extend_schema(
    tags=["Listas"],
    summary="Adicionar um filme a várias listas",
    description="Operação atômica: se algum ID for inválido ou de outra conta, nenhuma lista é alterada.",
    request=VincularListasSerializer,
    responses={
        200: inline_serializer("FilmeListasResposta", {"filme": serializers.IntegerField(), "listas": serializers.ListField(child=serializers.IntegerField())}),
        400: ERRO_400, 401: ERRO_401, 404: ERRO_404,
    },
    examples=[OpenApiExample("Duas listas", value={"lista_ids": [2, 3]}, request_only=True)],
)
class FilmeListasV1View(FilmeListasView):
    pass


@extend_schema(
    tags=["Listas"],
    summary="Adicionar um filme a uma lista",
    request=VincularFilmeSerializer,
    responses={
        200: inline_serializer("ListaFilmeResposta", {"lista": serializers.IntegerField(), "filme": serializers.IntegerField()}),
        400: ERRO_400, 401: ERRO_401, 404: ERRO_404,
    },
    examples=[OpenApiExample("Filme 1", value={"filme": 1}, request_only=True)],
)
class ListaFilmesV1View(ListaFilmesView):
    pass


@extend_schema(
    tags=["Listas"],
    summary="Retirar um filme de uma lista",
    responses={204: None, 401: ERRO_401, 404: ERRO_404},
)
class ListaFilmeDetailV1View(ListaFilmeDetailView):
    pass
