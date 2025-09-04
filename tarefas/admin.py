from django.contrib import admin
from .models import Tarefa

@admin.register(Tarefa)
class TarefaAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'status', 'criado_por', 'atribuido_para', 'data_criacao']
    list_filter = ['status', 'data_criacao', 'criado_por']
    search_fields = ['titulo', 'descricao']
    readonly_fields = ['data_criacao', 'data_atualizacao', 'data_conclusao']
    date_hierarchy = 'data_criacao'
