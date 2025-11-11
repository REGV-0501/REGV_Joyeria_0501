from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Usuario, InformacionPedido

class RegistroForm(UserCreationForm):
    email = forms.EmailField(required=True)
    nombre_real = forms.CharField(max_length=100, required=True)
    telefono = forms.CharField(max_length=15, required=True)
    
    class Meta:
        model = Usuario
        fields = ['username', 'email', 'nombre_real', 'telefono', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].widget.attrs.update({
                'class': 'form-input',
                'style': 'width: 80%; padding: 10px; margin-top: 5px; border-radius: 5px;'
            })

class InformacionEnvioForm(forms.ModelForm):
    class Meta:
        model = InformacionPedido
        fields = ['cp', 'ciudad', 'calle', 'numero', 'colonia']
        labels = {
            'cp': 'Código Postal',
            'ciudad': 'Ciudad',
            'calle': 'Calle',
            'numero': 'Número',
            'colonia': 'Colonia'
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].widget.attrs.update({
                'class': 'form-input',
                'style': 'width: 80%; padding: 10px; margin-top: 5px; border-radius: 5px;'
            })