from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from .models import Tarefa
from .forms import TarefaForm

def pagina_inicial(request):
    """Página inicial do sistema"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'tarefas/pagina_inicial.html')

def registrar_usuario(request):
    """Registrar novo usuário"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Conta criada com sucesso!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Erro ao criar conta. Verifique os dados.')
    else:
        form = UserCreationForm()
    
    return render(request, 'tarefas/registrar.html', {'form': form})

def fazer_login(request):
    """Fazer login no sistema"""
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Bem-vindo, {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Usuário ou senha incorretos.')
    
    return render(request, 'tarefas/login.html')

@login_required
def fazer_logout(request):
    """Fazer logout do sistema"""
    logout(request)
    messages.success(request, 'Logout realizado com sucesso!')
    return redirect('pagina_inicial')

@login_required
def dashboard(request):
    """Dashboard principal com todas as tarefas"""
    # Buscar tarefas criadas pelo usuário
    tarefas_criadas = Tarefa.objects.filter(criado_por=request.user)
    
    # Buscar tarefas atribuídas ao usuário
    tarefas_atribuidas = Tarefa.objects.filter(atribuido_para=request.user)
    
    # Buscar todas as tarefas para o dashboard
    todas_tarefas = Tarefa.objects.all()
    
    # Filtrar por status se solicitado
    status_filtro = request.GET.get('status')
    if status_filtro:
        todas_tarefas = todas_tarefas.filter(status=status_filtro)
    
    context = {
        'tarefas_criadas': tarefas_criadas,
        'tarefas_atribuidas': tarefas_atribuidas,
        'todas_tarefas': todas_tarefas,
        'status_choices': Tarefa.STATUS_CHOICES,
    }
    
    return render(request, 'tarefas/dashboard.html', context)

@login_required
def criar_tarefa(request):
    """Criar nova tarefa"""
    if request.method == 'POST':
        form = TarefaForm(request.POST)
        if form.is_valid():
            tarefa = form.save(commit=False)
            tarefa.criado_por = request.user
            tarefa.save()
            messages.success(request, 'Tarefa criada com sucesso!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Erro ao criar tarefa. Verifique os dados.')
    else:
        form = TarefaForm()
    
    return render(request, 'tarefas/criar_tarefa.html', {'form': form})

@login_required
def editar_tarefa(request, tarefa_id):
    """Editar tarefa existente"""
    tarefa = get_object_or_404(Tarefa, id=tarefa_id)
    
    # Verificar se o usuário pode editar a tarefa
    if tarefa.criado_por != request.user and tarefa.atribuido_para != request.user:
        messages.error(request, 'Você não tem permissão para editar esta tarefa.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = TarefaForm(request.POST, instance=tarefa)
        if form.is_valid():
            tarefa = form.save()
            
            # Salvar data de conclusão se status for "concluída"
            if tarefa.status == 'concluida':
                tarefa.salvar_conclusao()
            
            messages.success(request, 'Tarefa atualizada com sucesso!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Erro ao atualizar tarefa. Verifique os dados.')
    else:
        form = TarefaForm(instance=tarefa)
    
    return render(request, 'tarefas/editar_tarefa.html', {'form': form, 'tarefa': tarefa})

@login_required
def excluir_tarefa(request, tarefa_id):
    """Excluir tarefa"""
    tarefa = get_object_or_404(Tarefa, id=tarefa_id)
    
    # Verificar se o usuário pode excluir a tarefa
    if tarefa.criado_por != request.user:
        messages.error(request, 'Você não tem permissão para excluir esta tarefa.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        tarefa.delete()
        messages.success(request, 'Tarefa excluída com sucesso!')
        return redirect('dashboard')
    
    return render(request, 'tarefas/excluir_tarefa.html', {'tarefa': tarefa})

@login_required
def alterar_status_tarefa(request, tarefa_id):
    """Alterar status da tarefa via AJAX"""
    if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        tarefa = get_object_or_404(Tarefa, id=tarefa_id)
        novo_status = request.POST.get('status')
        
        # Verificar se o usuário pode alterar a tarefa
        if tarefa.criado_por != request.user and tarefa.atribuido_para != request.user:
            return JsonResponse({'success': False, 'message': 'Permissão negada'})
        
        if novo_status in dict(Tarefa.STATUS_CHOICES):
            tarefa.status = novo_status
            
            # Salvar data de conclusão se status for "concluída"
            if novo_status == 'concluida':
                tarefa.salvar_conclusao()
            
            tarefa.save()
            return JsonResponse({'success': True, 'message': 'Status atualizado'})
        
        return JsonResponse({'success': False, 'message': 'Status inválido'})
    
    return JsonResponse({'success': False, 'message': 'Método não permitido'})
