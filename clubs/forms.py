from django import forms

from .models import Club, ClubCategory


COMMON_WIDGETS = {
    'name': forms.TextInput(attrs={
        'class': 'glass-input',
        'placeholder': 'Nom du club',
    }),
    'description': forms.Textarea(attrs={
        'class': 'glass-input',
        'placeholder': 'Decrivez le club, ses objectifs et activites',
        'rows': 5,
    }),
    'image': forms.ClearableFileInput(attrs={
        'class': 'glass-input',
    }),
}


class BaseClubForm(forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=ClubCategory.objects.all(),
        empty_label='Choisir une categorie',
        widget=forms.Select(attrs={'class': 'glass-input'})
    )

    class Meta:
        model = Club
        fields = ['name', 'category', 'description', 'image']
        widgets = COMMON_WIDGETS


class ClubCreateForm(BaseClubForm):
    pass


class ClubProfileForm(BaseClubForm):
    pass
