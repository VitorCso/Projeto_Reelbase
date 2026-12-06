from hashlib import sha256

from django import forms

from .models import Categoria, Filme, ItemBacklog, TipoCategoria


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
        widgets = {"sinopse": forms.Textarea(attrs={"rows": 4})}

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
    )
    nota = forms.TypedChoiceField(
        label="Nota", required=False, coerce=int, empty_value=None,
        choices=[("", "Sem nota")] + [(n, f"{n} de 5") for n in range(1, 6)],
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
