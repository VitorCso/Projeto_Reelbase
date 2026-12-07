"""Cria dados de demonstração para a avaliação do Reelbase.

Uso: DEMO_PASSWORD=<senha> python src/backend/manage.py popular_demo

Rodar mais de uma vez não duplica nada: gêneros, filmes, contas, itens e listas
são encontrados pelo nome e atualizados.
"""

import os

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from backlog.descobrir import chave_cadastro
from backlog.models import Categoria, Filme, ItemBacklog, Lista, TipoCategoria


GENEROS = [
    "Ação", "Animação", "Comédia", "Crime", "Drama",
    "Fantasia", "Ficção científica", "Romance", "Suspense", "Terror",
]

# (título, ano, duração em minutos, gêneros, sinopse)
FILMES = [
    ("Central do Brasil", 1998, 113, ["Drama"],
     "Uma mulher que escreve cartas para analfabetos na estação Central acaba acompanhando um menino pelo sertão em busca do pai dele."),
    ("Cidade de Deus", 2002, 130, ["Drama", "Crime"],
     "Um jovem fotógrafo acompanha, ao longo de duas décadas, o crescimento do crime organizado na comunidade onde nasceu."),
    ("O Auto da Compadecida", 2000, 104, ["Comédia"],
     "João Grilo e Chicó vivem de pequenos golpes no sertão nordestino até que seus truques os levam a um julgamento inesperado."),
    ("Tropa de Elite", 2007, 115, ["Ação", "Crime"],
     "Um capitão do BOPE procura um substituto enquanto enfrenta a pressão de operações cada vez mais violentas no Rio de Janeiro."),
    ("Bacurau", 2019, 131, ["Suspense", "Drama"],
     "Os moradores de um povoado do sertão percebem que a cidade sumiu dos mapas e passam a ser alvo de forasteiros."),
    ("Que Horas Ela Volta?", 2015, 112, ["Drama"],
     "A chegada da filha de uma empregada doméstica muda a rotina da casa paulistana onde a mãe trabalha há anos."),
    ("Ainda Estou Aqui", 2024, 137, ["Drama"],
     "Durante a ditadura militar, uma mãe reorganiza a vida da família depois que o marido é levado e não volta para casa."),
    ("O Pagador de Promessas", 1962, 98, ["Drama"],
     "Um homem simples tenta cumprir a promessa de carregar uma cruz até uma igreja de Salvador e esbarra na recusa do padre."),
    ("Parasita", 2019, 132, ["Suspense", "Comédia"],
     "Uma família pobre se infiltra, um a um, nos empregos da casa de uma família rica, até que um segredo vem à tona."),
    ("A Viagem de Chihiro", 2001, 125, ["Animação", "Fantasia"],
     "Uma menina entra num mundo de espíritos e precisa trabalhar numa casa de banhos para salvar os pais."),
    ("Interestelar", 2014, 169, ["Ficção científica", "Drama"],
     "Com a Terra cada vez mais hostil, um grupo de astronautas atravessa um buraco de minhoca em busca de um novo lar."),
    ("O Poderoso Chefão", 1972, 175, ["Crime", "Drama"],
     "O filho mais novo de uma família mafiosa de Nova York é arrastado para os negócios que sempre quis evitar."),
    ("Pulp Fiction", 1994, 154, ["Crime"],
     "Histórias de dois matadores, um boxeador e a esposa de um chefe do crime se cruzam em Los Angeles."),
    ("O Fabuloso Destino de Amélie Poulain", 2001, 122, ["Comédia", "Romance"],
     "Uma garçonete tímida de Montmartre decide mudar em segredo a vida das pessoas ao seu redor."),
    ("Matrix", 1999, 136, ["Ficção científica", "Ação"],
     "Um programador descobre que a realidade em que vive é uma simulação e se junta à resistência contra as máquinas."),
    ("Corra!", 2017, 104, ["Terror", "Suspense"],
     "Um jovem visita a família da namorada pela primeira vez e percebe que a hospitalidade esconde algo perturbador."),
    ("Toy Story", 1995, 81, ["Animação", "Comédia"],
     "Os brinquedos de um menino ganham vida quando ninguém está olhando, e a chegada de um astronauta abala a liderança do caubói."),
    ("Mad Max: Estrada da Fúria", 2015, 120, ["Ação", "Ficção científica"],
     "Num deserto pós-apocalíptico, uma comandante foge de um tirano levando cinco mulheres, perseguida por um exército."),
    ("Divertida Mente", 2015, 95, ["Animação", "Comédia"],
     "As emoções de uma menina de onze anos tentam guiá-la durante a mudança da família para outra cidade."),
    ("Hereditário", 2018, 127, ["Terror"],
     "Depois da morte da avó, uma família começa a descobrir segredos sombrios sobre a própria linhagem."),
]

# Backlogs de exemplo: (título, status, nota, comentário)
BACKLOGS = {
    "demo_ana": [
        ("Central do Brasil", ItemBacklog.ASSISTIDO, 5, "A cena da carta final me pegou."),
        ("Cidade de Deus", ItemBacklog.ASSISTIDO, 5, "Montagem impecável."),
        ("Bacurau", ItemBacklog.ASSISTIDO, 4, ""),
        ("A Viagem de Chihiro", ItemBacklog.ASSISTIDO, 5, "Revi e continua perfeito."),
        ("Ainda Estou Aqui", ItemBacklog.QUERO_ASSISTIR, None, ""),
        ("Interestelar", ItemBacklog.QUERO_ASSISTIR, None, ""),
        ("Hereditário", ItemBacklog.ABANDONADO, 2, "Muito tenso para mim, parei na metade."),
    ],
    "demo_bruno": [
        ("Central do Brasil", ItemBacklog.ASSISTIDO, 4, ""),
        ("O Auto da Compadecida", ItemBacklog.ASSISTIDO, 5, "Dá para ver mil vezes."),
        ("Tropa de Elite", ItemBacklog.ASSISTIDO, 4, ""),
        ("Matrix", ItemBacklog.ASSISTIDO, 5, "Ainda é o melhor da trilogia."),
        ("Parasita", ItemBacklog.QUERO_ASSISTIR, None, ""),
        ("Pulp Fiction", ItemBacklog.ABANDONADO, 3, "Gostei dos diálogos, mas cansei."),
    ],
}

LISTAS = {
    "demo_ana": [("Favoritos", "Os que eu reveria hoje.", ["Central do Brasil", "Cidade de Deus", "A Viagem de Chihiro"])],
    "demo_bruno": [("Para o fim de semana", "Filmes leves para ver com a família.", ["O Auto da Compadecida", "Toy Story", "Divertida Mente"])],
}

CONTAS = [
    ("demo_ana", "ana.demo@example.com", "Ana", False),
    ("demo_bruno", "bruno.demo@example.com", "Bruno", False),
    ("demo_admin", "admin.demo@example.com", "Administração", True),
]

PERMISSOES_ADMIN = [
    "view_filme", "add_filme", "change_filme", "delete_filme",
    "view_categoria", "add_categoria", "change_categoria", "delete_categoria",
    "view_itembacklog",
]


class Command(BaseCommand):
    help = "Cria gêneros, filmes, contas e backlogs de demonstração (senha em DEMO_PASSWORD)."

    def handle(self, *args, **options):
        senha = os.getenv("DEMO_PASSWORD", "")
        if not senha:
            raise CommandError("Defina a variável DEMO_PASSWORD com a senha das contas de demonstração.")
        try:
            validate_password(senha)
        except ValidationError as erro:
            raise CommandError("DEMO_PASSWORD fraca: " + " ".join(erro.messages)) from erro

        with transaction.atomic():
            generos = self.criar_generos()
            filmes = self.criar_filmes(generos)
            usuarios = self.criar_contas(senha)
            itens = self.criar_backlogs(usuarios, filmes)
            listas = self.criar_listas(usuarios, filmes)

        self.stdout.write(self.style.SUCCESS(
            f"Demonstração pronta: {len(generos)} gêneros, {len(filmes)} filmes, "
            f"{len(usuarios)} contas, {itens} itens de backlog e {listas} listas."
        ))

    def criar_generos(self):
        tipo, _ = TipoCategoria.objects.get_or_create(nome=TipoCategoria.GENERO)
        generos = {}
        for nome in GENEROS:
            categoria = Categoria.objects.filter(tipo=tipo, nome__iexact=nome).first()
            if categoria is None:
                categoria = Categoria.objects.create(tipo=tipo, nome=nome)
            elif categoria.nome != nome:
                # Corrige nomes cadastrados em caixa alta, como "DRAMA".
                categoria.nome = nome
                categoria.save(update_fields=["nome"])
            generos[nome] = categoria
        return generos

    def criar_filmes(self, generos):
        filmes = {}
        for titulo, ano, duracao, nomes_generos, sinopse in FILMES:
            chave = chave_cadastro(titulo, ano)
            filme = Filme.objects.filter(titulo__iexact=titulo, ano_lancamento=ano).first()
            if filme is None:
                # Mesma chave do cadastro manual: a importação pelo TMDB reaproveita este filme.
                filme = Filme.objects.create(
                    titulo=titulo, ano_lancamento=ano, duracao=duracao, sinopse=sinopse, chave_cadastro=chave
                )
            else:
                # Filme já cadastrado pela equipe: preserva os dados e só preenche o que estiver vazio.
                alterados = []
                if not filme.duracao:
                    filme.duracao, alterados = duracao, alterados + ["duracao"]
                if not filme.sinopse:
                    filme.sinopse, alterados = sinopse, alterados + ["sinopse"]
                if not filme.chave_cadastro and not Filme.objects.filter(chave_cadastro=chave).exists():
                    filme.chave_cadastro, alterados = chave, alterados + ["chave_cadastro"]
                if alterados:
                    filme.save(update_fields=alterados)
            if not filme.generos.exists():
                filme.generos.set([generos[nome] for nome in nomes_generos])
            filmes[titulo] = filme
        return filmes

    def criar_contas(self, senha):
        modelo = get_user_model()
        permissoes = list(Permission.objects.filter(content_type__app_label="backlog", codename__in=PERMISSOES_ADMIN))
        usuarios = {}
        for username, email, nome, administra in CONTAS:
            usuario, _ = modelo.objects.get_or_create(username=username, defaults={"email": email})
            usuario.email = email
            usuario.first_name = nome
            usuario.is_staff = administra
            usuario.is_superuser = False
            usuario.is_active = True
            usuario.set_password(senha)
            usuario.save()
            if administra:
                usuario.user_permissions.set(permissoes)
            usuarios[username] = usuario
        return usuarios

    def criar_backlogs(self, usuarios, filmes):
        total = 0
        for username, itens in BACKLOGS.items():
            for titulo, status, nota, comentario in itens:
                item = ItemBacklog.objects.filter(usuario=usuarios[username], filme=filmes[titulo]).first()
                if item is None:
                    item = ItemBacklog(usuario=usuarios[username], filme=filmes[titulo])
                item.status, item.nota, item.comentario = status, nota, comentario
                item.full_clean()
                item.save()
                total += 1
        return total

    def criar_listas(self, usuarios, filmes):
        total = 0
        for username, listas in LISTAS.items():
            for nome, descricao, titulos in listas:
                lista, _ = Lista.objects.update_or_create(
                    usuario=usuarios[username], nome=nome, defaults={"descricao": descricao}
                )
                lista.filmes.add(*[filmes[titulo] for titulo in titulos])
                total += 1
        return total
