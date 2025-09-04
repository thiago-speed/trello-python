from django import forms
from django.contrib.auth.models import User
from .models import Tarefa

class TarefaForm(forms.ModelForm):
    class Meta:
        model = Tarefa
        fields = ['titulo', 'descricao', 'status', 'atribuido_para']
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Digite o título da tarefa'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Digite a descrição da tarefa'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'atribuido_para': forms.Select(attrs={
                'class': 'form-control'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar apenas usuários ativos para atribuição
        self.fields['atribuido_para'].queryset = User.objects.filter(is_active=True)
        self.fields['atribuido_para'].empty_label = "Selecione um usuário (opcional)"
