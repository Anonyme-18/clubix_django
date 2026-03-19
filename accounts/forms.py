from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


class LoginForm(AuthenticationForm):
    """Custom login form with styled widgets."""

    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'placeholder': "Nom d'utilisateur",
            'class': 'glass-input',
            'autocomplete': 'username',
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Mot de passe',
            'class': 'glass-input',
            'autocomplete': 'current-password',
        })
    )


class SignupForm(UserCreationForm):
    """Custom signup form with styled widgets."""

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'Adresse email',
            'class': 'glass-input',
        })
    )
    role = forms.ChoiceField(
        choices=[
            ('member', 'Membre'),
            ('club_manager', 'Responsable de club'),
        ],
        widget=forms.Select(attrs={
            'class': 'glass-input',
        }),
        initial='member',
    )

    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name', 'last_name',
            'student_id', 'role', 'password1', 'password2',
        )
        widgets = {
            'username': forms.TextInput(attrs={
                'placeholder': "Nom d'utilisateur",
                'class': 'glass-input',
            }),
            'first_name': forms.TextInput(attrs={
                'placeholder': 'Prenom',
                'class': 'glass-input',
            }),
            'last_name': forms.TextInput(attrs={
                'placeholder': 'Nom de famille',
                'class': 'glass-input',
            }),
            'student_id': forms.TextInput(attrs={
                'placeholder': 'Matricule etudiant',
                'class': 'glass-input',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'placeholder': 'Mot de passe',
            'class': 'glass-input',
        })
        self.fields['password2'].widget.attrs.update({
            'placeholder': 'Confirmer le mot de passe',
            'class': 'glass-input',
        })
