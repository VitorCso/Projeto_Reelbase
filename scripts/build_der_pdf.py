from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, HRFlowable, KeepTogether, PageBreak, PageTemplate,
    Paragraph, Spacer, Table, TableStyle,
)
from svglib.svglib import svg2rlg


ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "docs" / "modelagem" / "banco-de-dados"
BASE_PDF = MODEL_DIR / "Reelbase_DER_Modelo_Logico_original.pdf"
PARTIAL_PDF = MODEL_DIR / "_der-atualizado-miolo.pdf"
FINAL_PDF = MODEL_DIR / "Reelbase_DER_Modelo_Logico_atualizado.pdf"


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("title", parent=base["Title"], fontName="Helvetica-Bold", fontSize=16, leading=20, textColor=colors.HexColor("#24527a"), spaceAfter=5),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=15, textColor=colors.HexColor("#24527a"), spaceBefore=4, spaceAfter=5),
        "h3": ParagraphStyle("h3", parent=base["Heading3"], fontName="Helvetica-Bold", fontSize=10, leading=12, textColor=colors.HexColor("#24527a"), spaceBefore=4, spaceAfter=3),
        "body": ParagraphStyle("body", parent=base["BodyText"], fontName="Helvetica", fontSize=7.8, leading=10, spaceAfter=4),
        "small": ParagraphStyle("small", parent=base["BodyText"], fontName="Helvetica", fontSize=6.7, leading=8.2, spaceAfter=2),
        "caption": ParagraphStyle("caption", parent=base["BodyText"], fontName="Helvetica-Oblique", fontSize=7, leading=9, alignment=TA_CENTER, textColor=colors.HexColor("#5d6873"), spaceBefore=3),
        "cell": ParagraphStyle("cell", parent=base["BodyText"], fontName="Helvetica", fontSize=6.4, leading=7.5),
        "cellbold": ParagraphStyle("cellbold", parent=base["BodyText"], fontName="Helvetica-Bold", fontSize=6.4, leading=7.5),
    }


def P(text, style):
    return Paragraph(text, style)


def table(rows, widths, st, header=True):
    wrapped = []
    for ri, row in enumerate(rows):
        wrapped.append([P(str(v), st["cellbold"] if header and ri == 0 else st["cell"]) for v in row])
    t = Table(wrapped, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#c5d2df")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    if header:
        commands += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dce8f2"))]
    for ri in range(1 if header else 0, len(rows)):
        if ri % 2 == 0:
            commands.append(("BACKGROUND", (0, ri), (-1, ri), colors.HexColor("#f7f9fb")))
    t.setStyle(TableStyle(commands))
    return t


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#9fb8cf"))
    canvas.setLineWidth(0.5)
    canvas.line(24 * mm, 277 * mm, 186 * mm, 277 * mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(colors.HexColor("#536575"))
    canvas.drawString(24 * mm, 280 * mm, "Reelbase  ·  Diagrama Entidade-Relacionamento e Modelo Lógico de Dados")
    canvas.drawRightString(186 * mm, 12 * mm, f"Página {doc.page + 1}")
    canvas.restoreState()


def diagram(st):
    rows = [
        ["Entidade", "Atributos e restrições principais"],
        ["AUTH_USER", "id PK; username UNIQUE; autenticação e permissões"],
        ["EmailCadastro", "id PK; email UNIQUE; usuario_id FK UNIQUE"],
        ["Filme", "id PK; titulo; ano_lancamento; tmdb_id UNIQUE NULL; sinopse; duracao; poster; poster_tmdb; chave_cadastro UNIQUE NULL"],
        ["Lista", "id PK; usuario_id FK; nome VARCHAR(60); descricao VARCHAR(300); UNIQUE(usuario_id, nome)"],
        ["Lista_Filme", "id PK; lista_id FK; filme_id FK; UNIQUE(lista_id, filme_id)"],
        ["ItemBacklog", "id PK; usuario_id FK; filme_id FK; status; status_atualizado_em; nota 1..5; comentario ≤ 1000; comentado_em; comentario_editado_em; UNIQUE(usuario_id, filme_id)"],
        ["Categoria / TipoCategoria", "categoria: tipo_id FK e UNIQUE(tipo_id, nome); tipo: nome UNIQUE; filme_generos: UNIQUE(filme_id, categoria_id)"],
    ]
    svg = svg2rlg(str(MODEL_DIR / "der-atualizado.svg"))
    factor = (160 * mm) / svg.width
    svg.scale(factor, factor)
    svg.width *= factor
    svg.height *= factor
    return [P("3.2  Diagrama do modelo lógico", st["h2"]), svg, P("Figura 2 — Diagrama lógico atualizado pelas migrações 0001–0007.", st["caption"]), Spacer(1, 3), table(rows, [42 * mm, 120 * mm], st)]


def build():
    st = styles()
    doc = BaseDocTemplate(str(PARTIAL_PDF), pagesize=A4, leftMargin=24 * mm, rightMargin=24 * mm, topMargin=20 * mm, bottomMargin=18 * mm, title="Reelbase — DER e Modelo Lógico atualizado")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")
    doc.addPageTemplates([PageTemplate(id="all", frames=frame, onPage=header_footer)])
    story = []
    # Page 2
    story += [P("1  Contexto e objetivo", st["h2"]), P("O Reelbase é uma aplicação web de backlog de filmes, desenvolvida com Django e MySQL 8. O sistema mantém um catálogo de filmes classificados por gênero e permite que cada usuário organize filmes em listas pessoais e registre, para cada filme, um status de acompanhamento (Quero assistir, Assistido ou Abandonado), uma nota e um comentário. Esses registros alimentam o relatório do usuário, com totais e nota média. A versão exata do MySQL em produção ainda será confirmada no Railway com SELECT VERSION().", st["body"]), P("2  Modelo conceitual", st["h2"]), P("As entidades e cardinalidades da Fase 1 foram preservadas. Usuário possui listas e itens de backlog; listas e filmes formam uma relação N:N; filmes e categorias formam uma relação N:N; cada categoria pertence a um tipo; e o e-mail de cadastro é opcional e único por usuário.", st["body"]), table([["Relacionamento", "Cardinalidade", "Regra"], ["Usuário — Lista", "1 : 0..N", "Cada lista tem um dono."], ["Usuário — ItemBacklog", "1 : 0..N", "Um item por par usuário–filme."], ["Lista — Filme", "0..N : 0..N", "Um filme pode estar em várias listas, uma vez por lista."], ["Filme — Categoria", "0..N : 0..N", "Gêneros opcionais e múltiplos."], ["Categoria — TipoCategoria", "0..N : 1", "Cada categoria pertence a um tipo."]], [48*mm, 28*mm, 86*mm], st), PageBreak()]
    # Page 3
    story += [P("2.2  Diagrama entidade-relacionamento", st["h2"]), P("A Figura 1 do documento-base permanece válida: as novas migrações alteram atributos e regras do modelo lógico, sem alterar as entidades ou cardinalidades conceituais.", st["body"]), Spacer(1, 125 * mm), P("Figura 1 — DER conceitual preservado da Fase 1; os atributos atualizados aparecem no diagrama lógico e no dicionário de dados.", st["caption"]), PageBreak()]
    # Page 4
    story += [P("2.3  Descrição das entidades", st["h2"]), table([["Entidade", "Papel e atributos atualizados"], ["Usuário", "Conta de autenticação e permissões do Django."], ["E-mail de cadastro", "E-mail único no fluxo público, com relação 1:0..1 com usuário."], ["Filme", "Título, ano, sinopse, duração, pôster enviado, poster_tmdb e identificadores de catálogo/TMDB."], ["Categoria / TipoCategoria", "Classificação de filmes por gênero, agrupada por tipo."], ["Lista", "Coleção pessoal com nome de até 60 e descrição de até 300 caracteres."], ["ItemBacklog", "Status, data do status, nota 1–5, comentário de até 1000 caracteres e datas de criação/edição do comentário."]], [40*mm, 122*mm], st), P("3  Modelo lógico para MySQL 8", st["h2"]), P("O modelo lógico usa os nomes reais das tabelas do Django. As tabelas internas de grupos, permissões, sessões, migrações e administração ficam fora do recorte.", st["body"]), PageBreak()]
    # Page 5
    story += diagram(st) + [PageBreak()]
    # Page 6
    story += [P("3.3  Chaves estrangeiras e unicidades", st["h2"]), table([["Tabela", "FK", "Referência", "Unicidade"], ["contas_emailcadastro", "usuario_id", "auth_user.id", "UQ(usuario_id)"], ["backlog_lista", "usuario_id", "auth_user.id", "UQ(usuario_id, nome)"], ["backlog_itembacklog", "usuario_id / filme_id", "auth_user.id / backlog_filme.id", "UQ(usuario_id, filme_id)"], ["backlog_categoria", "tipo_id", "backlog_tipocategoria.id", "UQ(tipo_id, nome)"], ["backlog_lista_filmes", "lista_id / filme_id", "backlog_lista.id / backlog_filme.id", "UQ(lista_id, filme_id)"], ["backlog_filme_generos", "filme_id / categoria_id", "backlog_filme.id / backlog_categoria.id", "UQ(filme_id, categoria_id)"]], [45*mm, 38*mm, 42*mm, 37*mm], st), P("Todas as FKs do domínio são obrigatórias. A associação entre lista e filme preserva o catálogo, o backlog e os dados de nota/comentário quando o vínculo é removido.", st["body"]), P("4  Dicionário de dados", st["h2"]), P("Tipos abaixo representam o mapeamento esperado no MySQL 8; o banco de desenvolvimento/testes continua sendo SQLite.", st["body"]), PageBreak()]
    # Page 7
    story += [P("4.1  Contas, catálogo e gêneros", st["h2"]), table([["Tabela", "Campos principais"], ["auth_user", "id INT PK AI; username VARCHAR(150) UNIQUE; password VARCHAR(128); is_active, is_staff, is_superuser; last_login NULL; date_joined."], ["contas_emailcadastro", "id BIGINT PK AI; email VARCHAR(254) UNIQUE; usuario_id INT FK UNIQUE."], ["backlog_tipocategoria", "id BIGINT PK AI; nome VARCHAR(60) UNIQUE."], ["backlog_categoria", "id BIGINT PK AI; nome VARCHAR(60); tipo_id BIGINT FK; UNIQUE(tipo_id, nome)."], ["backlog_filme", "id BIGINT PK AI; titulo VARCHAR(255); ano_lancamento SMALLINT UNSIGNED NULL; tmdb_id BIGINT UNSIGNED NULL UNIQUE; sinopse TEXT; duracao SMALLINT UNSIGNED NULL; poster VARCHAR(100); poster_tmdb VARCHAR(300); chave_cadastro VARCHAR(64) NULL UNIQUE."], ["backlog_filme_generos", "id BIGINT PK AI; filme_id BIGINT FK; categoria_id BIGINT FK; UNIQUE(filme_id, categoria_id)."]], [45*mm, 119*mm], st), P("O poster_tmdb é opcional e representa a URL externa retornada pelo TMDB; poster representa o arquivo enviado e permanece independente do fluxo manual.", st["body"]), PageBreak()]
    # Page 8
    story += [P("4.2  Listas", st["h2"]), table([["Campo", "Tipo MySQL", "Nulo", "Restrição / descrição"], ["id", "BIGINT", "Não", "PK, AI."], ["usuario_id", "INT", "Não", "FK para auth_user.id."], ["nome", "VARCHAR(60)", "Não", "UQ composta (usuario_id, nome)."], ["descricao", "VARCHAR(300)", "Não", "Default vazio; descrição opcional no formulário." ]], [30*mm, 35*mm, 20*mm, 79*mm], st), P("4.3  Associação lista–filme", st["h3"]), table([["Campo", "Tipo", "Regra"], ["lista_id", "BIGINT NOT NULL", "FK para backlog_lista.id."], ["filme_id", "BIGINT NOT NULL", "FK para backlog_filme.id."], ["combinação", "—", "UNIQUE(lista_id, filme_id); evita duplicatas sem excluir o filme nem o backlog."]], [35*mm, 35*mm, 94*mm], st), P("A API valida todas as listas antes de criar vínculos, garantindo rejeição atômica quando uma lista é inválida ou pertence a outra conta.", st["body"]), PageBreak()]
    # Page 9
    story += [P("4.4  Backlog", st["h2"]), table([["Campo", "Tipo MySQL", "Nulo", "Restrição / descrição"], ["usuario_id", "INT", "Não", "FK; participa de UNIQUE(usuario_id, filme_id)."], ["filme_id", "BIGINT", "Não", "FK; participa de UNIQUE(usuario_id, filme_id)."], ["status", "VARCHAR(20)", "Sim", "Quero assistir, Assistido ou Abandonado; pode ser limpo."], ["status_atualizado_em", "DATETIME(6)", "Sim", "Atualizado quando o status muda."], ["nota", "SMALLINT UNSIGNED", "Sim", "Validator 1–5 e CheckConstraint; preservada ao limpar status."], ["comentario", "TEXT", "Não", "Default vazio; MaxLengthValidator de 1000 caracteres."], ["comentado_em", "DATETIME(6)", "Sim", "Data da criação do comentário."], ["comentario_editado_em", "DATETIME(6)", "Sim", "Data da edição do comentário." ]], [35*mm, 38*mm, 18*mm, 73*mm], st), P("5  Regras de integridade e situação da implementação", st["h2"]), P("A migração 0004 aplica a nota em dois níveis: validators no Django e CheckConstraint no banco. O limite do comentário é aplicado pelo validator do modelo/formulário/serializador. As migrações 0005, 0006 e 0007 refletem, respectivamente, listas, poster_tmdb e datas dos comentários.", st["body"]), PageBreak()]
    # Page 10
    story += [P("5.1  Restrições do banco (MySQL 8)", st["h2"]), table([["Restrição", "Onde se aplica", "Aplicação"], ["PK e FK", "Todas as tabelas do domínio", "Chaves próprias, FKs NOT NULL e CASCADE conforme modelos."], ["Unicidade simples", "username, e-mail, tipo, tmdb_id, chave_cadastro", "Garantida pelo banco quando o valor está preenchido."], ["Unicidade composta", "categoria, lista, item, lista_filme, filme_genero", "Impede duplicatas por escopo e associação."], ["Nota", "backlog_itembacklog.nota", "CheckConstraint: NULL ou valor entre 1 e 5."], ["Nulidade", "status, nota, datas, tmdb_id etc.", "Segue null=True/blank=True dos modelos." ]], [38*mm, 64*mm, 62*mm], st), P("5.2  Validações da aplicação (Django)", st["h2"]), table([["Regra", "Onde", "Comportamento"], ["Status", "serializador/API", "Aceita os três status ou null; limpeza preserva nota e comentário."], ["Comentário", "modelo, formulário e serializador", "Até 1000 caracteres; datas distinguem criação e edição."], ["Escopo", "views, relatórios e listas", "Usuário acessa apenas seus itens, listas e vínculos."], ["TMDB", "client.py e importar", "Token no backend, timeout, erros, dados incompletos e tmdb_id único." ]], [32*mm, 50*mm, 82*mm], st), PageBreak()]
    # Page 11
    story += [P("5.3  Revisão das migrações", st["h2"]), table([["Migração", "Alteração documentada"], ["0004_regras_nota_comentario", "nota nullable com validators 1–5 e CheckConstraint; comentário com MaxLengthValidator(1000)."], ["0005_listas_nome_descricao", "nome de lista com max_length=60; descricao opcional com max_length=300."], ["0006_poster_tmdb", "poster_tmdb URLField opcional de até 300 caracteres."], ["0007_datas_do_comentario", "comentado_em e comentario_editado_em; backfill usa status_atualizado_em ou agora." ]], [55*mm, 109*mm], st), P("5.4  Dados calculados", st["h3"]), P("A nota média, totais por status, total de comentários e CSV são calculados pelo ORM a partir de backlog_itembacklog. Não existe tabela de relatório.", st["body"]), P("5.5  Fontes e versão analisada", st["h3"]), P("Foram consultados os modelos, formulários, serializadores, relatórios, cliente TMDB e as migrações 0004_regras_nota_comentario, 0005_listas_nome_descricao, 0006_poster_tmdb e 0007_datas_do_comentario da branch feat/concluir-pendencias. O esquema foi revisado sem acesso ao banco de produção; a identificação MySQL 8 permanece até a confirmação da versão exata no Railway.", st["body"]), P("O PDF-base original foi preservado. Esta versão atualizada foi gerada a partir desta fonte editável e dos diagramas Draw.io/SVG.", st["body"])]
    doc.build(story)
    original = PdfReader(str(BASE_PDF))
    body = PdfReader(str(PARTIAL_PDF))
    writer = PdfWriter()
    writer.add_page(original.pages[0])
    writer.add_page(body.pages[0])
    # Preserve the original conceptual diagram page and its visual notation.
    writer.add_page(original.pages[2])
    for page in body.pages[2:]:
        writer.add_page(page)
    with FINAL_PDF.open("wb") as f:
        writer.write(f)
    PARTIAL_PDF.unlink(missing_ok=True)


if __name__ == "__main__":
    build()
