from django import forms

from . import models


class BloodForm(forms.ModelForm):
    BLOODGROUP_CHOICES = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('O+', 'O+'), ('O-', 'O-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
    ]
    bloodgroup = forms.ChoiceField(choices=BLOODGROUP_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))

    class Meta:
        model=models.Stock
        fields=['bloodgroup','unit']

class RequestForm(forms.ModelForm):
    BLOODGROUP_CHOICES = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('O+', 'O+'), ('O-', 'O-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
    ]
    bloodgroup = forms.ChoiceField(choices=BLOODGROUP_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))

    class Meta:
        model=models.BloodRequest
        fields=['patient_name','patient_age','reason','bloodgroup','unit']
