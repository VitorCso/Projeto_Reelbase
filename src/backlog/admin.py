from django.contrib import admin

from .models import Filme, ItemBacklog, Lista

admin.site.register(Filme)
admin.site.register(ItemBacklog)
admin.site.register(Lista)
