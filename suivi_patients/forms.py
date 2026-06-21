from django import forms
from .models import Patient, CustomUser, RendezVous, Consultation, Facture, DossierMedical

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = '__all__'
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date'}),
            'genre': forms.RadioSelect(choices=Patient.GENRE_CHOICES),
            'photo_id': forms.FileInput(attrs={'accept': 'image/*'}),
        }


# Formulaire de modification du profil utilisateur
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'telephone', 'photo']
        widgets = {
            'photo': forms.FileInput(attrs={'accept': 'image/*'}),
        }

class RendezVousForm(forms.ModelForm):
    date_heure = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        input_formats=['%Y-%m-%dT%H:%M']
    )

    class Meta:
        model = RendezVous
        fields = ['patient', 'medecin', 'date_heure', 'duree', 'motif', 'type_rdv']

class ConsultationForm(forms.ModelForm):
    class Meta:
        model = Consultation
        fields = ['symptomes', 'diagnostic', 'prescription', 'pieces_jointes']
        widgets = {
            'symptomes': forms.Textarea(attrs={'rows': 4}),
            'diagnostic': forms.Textarea(attrs={'rows': 4}),
            'prescription': forms.Textarea(attrs={'rows': 6}),
        }




#bill form


class FactureForm(forms.ModelForm):
    class Meta:
        model = Facture
        fields = ['patient', 'montant', 'statut_paiement']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-control'}),
            'montant': forms.NumberInput(attrs={'class': 'form-control'}),
            'statut_paiement': forms.Select(attrs={'class': 'form-control'}),
        }


class DossierForm(forms.ModelForm):
    class Meta:
        model = DossierMedical
        fields = ['allergies', 'antecedents', 'vaccins', 'notes']
        widgets = {
            'allergies': forms.Textarea(attrs={'rows': 3}),
            'antecedents': forms.Textarea(attrs={'rows': 4}),
            'vaccins': forms.Textarea(attrs={'rows': 2}),
            'notes': forms.Textarea(attrs={'rows': 5}),
        }