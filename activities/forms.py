from django import forms

from .models import Event


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'location', 'date', 'image']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'glass-input',
                'placeholder': 'Titre de l evenements',
            }),
            'description': forms.Textarea(attrs={
                'class': 'glass-input',
                'placeholder': 'Decrivez l evenements, l agenda et les intervenants',
                'rows': 4,
            }),
            'location': forms.TextInput(attrs={
                'class': 'glass-input',
                'placeholder': 'Lieu de l evenements',
            }),
            'date': forms.DateTimeInput(attrs={
                'class': 'glass-input',
                'type': 'datetime-local',
            }, format='%Y-%m-%dT%H:%M'),
            'image': forms.ClearableFileInput(attrs={
                'class': 'glass-input',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['date'].input_formats = ['%Y-%m-%dT%H:%M']
