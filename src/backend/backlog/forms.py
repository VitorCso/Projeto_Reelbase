from hashlib import sha256

from django import forms

from .models import Categoria, Filme, ItemBacklog, Lista, TipoCategoria


class CatalogoFiltroForm(forms.Form):
    q = forms.CharField(label="Título", required=False, max_length=255)
    genero = forms.ModelChoiceField(
        label="Gênero",
        queryset=Categoria.objects.filter(tipo__nome=TipoCategoria.GENERO),
        empty_label="Todos",
        required=False,
    )
    ano = forms.IntegerField(label="Ano", required=False, min_value=1, max_value=9999)
    avaliacao = forms.DecimalField(
        label="Nota média mínima", required=False, min_value=0, max_digits=7, decimal_places=2
    )


class PosterField(forms.ImageField):
    def to_python(self, data):
        if data and data.size > 2 * 1024 * 1024:
            raise forms.ValidationError("Envie um pôster de até 2 MB.")
        arquivo = super().to_python(data)
        if arquivo and arquivo.image.format not in {"JPEG", "PNG"}:
            raise forms.ValidationError("Envie um pôster em JPG ou PNG.")
        return arquivo


class FilmeForm(forms.ModelForm):
    ano_lancamento = forms.IntegerField(
        label="Ano de lançamento", min_value=1, max_value=9999
    )
    duracao = forms.IntegerField(label="Duração (minutos)", min_value=1, max_value=32767, required=False)
    poster = PosterField(label="Pôster", required=False, help_text="JPG ou PNG de até 2 MB.")

    class Meta:
        model = Filme
        fields = ("titulo", "ano_lancamento", "sinopse", "duracao", "generos", "poster")
        labels = {"titulo": "Título", "generos": "Gêneros"}
        widgets = {
            "sinopse": forms.Textarea(attrs={"rows": 4}),
            "generos": forms.CheckboxSelectMultiple,
        }

    def clean(self):
        dados = super().clean()
        titulo, ano = dados.get("titulo"), dados.get("ano_lancamento")
        if titulo and ano and Filme.objects.filter(
            titulo__iexact=titulo, ano_lancamento=ano
        ).exclude(pk=self.instance.pk).exists():
            self.add_error("titulo", "Já existe um filme com este título e ano.")
        return dados

    def save(self, commit=True):
        titulo = self.cleaned_data["titulo"].casefold()
        ano = self.cleaned_data["ano_lancamento"]
        self.instance.chave_cadastro = sha256(f"{ano}:{titulo}".encode()).hexdigest()
        return super().save(commit)


class ItemBacklogForm(forms.ModelForm):
    status = forms.ChoiceField(
        label="Status", required=False,
        choices=[("", "Sem status")] + list(ItemBacklog.STATUS_CHOICES),
        widget=forms.RadioSelect,
    )
    nota = forms.TypedChoiceField(
        label="Nota", required=False, coerce=int, empty_value=None,
        choices=[("", "Sem nota")] + [(n, f"{n} de 5") for n in range(1, 6)],
        widget=forms.RadioSelect,
    )
    comentario = forms.CharField(
        label="Comentário", required=False, max_length=1000,
        widget=forms.Textarea(attrs={"rows": 4, "maxlength": 1000}),
        help_text="Até 1000 caracteres.",
    )

    class Meta:
        model = ItemBacklog
        fields = ("status", "nota", "comentario")

    def clean_status(self):
        return self.cleaned_data["status"] or None


class MeuBacklogFiltroForm(forms.Form):
    status = forms.ChoiceField(
        label="Status", required=False,
        choices=[("", "Todos")] + list(ItemBacklog.STATUS_CHOICES) + [("sem", "Sem status")],
    )


class ListaForm(forms.ModelForm):
    class Meta:
        model = Lista
        fields = ("nome", "descricao")
        labels = {"nome": "Nome da lista", "descricao": "Descrição (opcional)"}
        help_texts = {"nome": "Até 60 caracteres."}

    def __init__(self, *args, usuario, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuario = usuario

    def clean_nome(self):
        nome = self.cleaned_data["nome"].strip()
        if not nome:
            raise forms.ValidationError("Informe o nome da lista.")
        if Lista.objects.filter(usuario=self.usuario, nome__iexact=nome).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Você já tem uma lista com esse nome.")
        return nome

    def save(self, commit=True):
        self.instance.usuario = self.usuario
        return super().save(commit)


class AdicionarAListasForm(forms.Form):
    listas = forms.ModelMultipleChoiceField(
        label="Suas listas", queryset=Lista.objects.none(), widget=forms.CheckboxSelectMultiple,
        error_messages={"required": "Escolha pelo menos uma lista."},
    )

    def __init__(self, *args, usuario, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["listas"].queryset = Lista.objects.filter(usuario=usuario)


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ("nome", "tipo")
        labels = {"nome": "Nome", "tipo": "Tipo"}
        help_texts = {"nome": "Até 60 caracteres, sem repetir dentro do mesmo tipo."}

    def clean(self):
        dados = super().clean()
        nome, tipo = (dados.get("nome") or "").strip(), dados.get("tipo")
        if nome and tipo and Categoria.objects.filter(nome__iexact=nome, tipo=tipo).exclude(pk=self.instance.pk).exists():
            self.add_error("nome", "Já existe uma categoria com esse nome neste tipo.")
        dados["nome"] = nome
        return dados
