from django.contrib import admin

from .forms import FilmeForm
from .models import Categoria, Filme, ItemBacklog, Lista, TipoCategoria

class FilmeAdminForm(FilmeForm):
    class Meta(FilmeForm.Meta):
        fields = (*FilmeForm.Meta.fields, "tmdb_id")


@admin.register(Filme)
class FilmeAdmin(admin.ModelAdmin):
    form = FilmeAdminForm


admin.site.register(ItemBacklog)
admin.site.register(Lista)
admin.site.register(Categoria)
admin.site.register(TipoCategoria)
