from django import forms
from .models import Account 

class AccountForm(forms.ModelForm):
    class Meta:
        model = Account
        fields = ['bank_name', 'card_number', 'balance']
        widgets = {
            'bank_name': forms.TextInput(attrs={'class': 'form-control'}),
            'card_number': forms.TextInput(attrs={'class': 'form-control'}),
            'balance': forms.NumberInput(attrs={'class': 'form-control'}),
        }       

    