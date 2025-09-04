from django.urls import path
from . import views

urlpatterns = [
    # Páginas de autenticação
    path('', views.pagina_inicial, name='pagina_inicial'),
    path('registrar/', views.registrar_usuario, name='registrar'),
    path('login/', views.fazer_login, name='login'),
    path('logout/', views.fazer_logout, name='logout'),
    
    # Dashboard e tarefas
    path('dashboard/', views.dashboard, name='dashboard'),
    path('tarefa/criar/', views.criar_tarefa, name='criar_tarefa'),
    path('tarefa/<int:tarefa_id>/editar/', views.editar_tarefa, name='editar_tarefa'),
    path('tarefa/<int:tarefa_id>/excluir/', views.excluir_tarefa, name='excluir_tarefa'),
    path('tarefa/<int:tarefa_id>/alterar-status/', views.alterar_status_tarefa, name='alterar_status_tarefa'),
]
