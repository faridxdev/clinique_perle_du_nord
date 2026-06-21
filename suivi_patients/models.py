from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator

# 5.1 Gestion des Utilisateurs
class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('ADMIN', 'Administrateur'),
        ('MEDECIN', 'Médecin'),
        ('SECRETAIRE', 'Secrétaire'),
        ('INFIRMIER', 'Infirmier'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    telephone = models.CharField(max_length=20, blank=True, validators=[RegexValidator(r'^\+?1?\d{9,15}$')])
    photo = models.ImageField(upload_to='profiles/', blank=True, null=True)

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"

# 5.3 Gestion des Médecins
class Medecin(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'MEDECIN'})
    specialite = models.CharField(max_length=100)
    certification = models.FileField(upload_to='certifications/', blank=True)
    horaires = models.JSONField(default=dict)  # ex: {"lundi": ["08:00-12:00", "14:00-18:00"]}

    def __str__(self):
        return f"Dr. {self.user.last_name} - {self.specialite}"

# 5.2 Gestion des Patients
class Patient(models.Model):
    GENRE_CHOICES = [('H', 'Homme'), ('F', 'Femme'), ('A', 'Autre')]
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    genre = models.CharField(max_length=1, choices=GENRE_CHOICES)
    adresse = models.TextField()
    telephone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    # Make insurance number optional (not required). Allow blanks and nulls.
    # Note: unique constraint removed to allow multiple patients without an insurance number.
    numero_assurance = models.CharField(max_length=50, unique=False, blank=True, null=True)
    groupe_sanguin = models.CharField(max_length=5, blank=True)
    photo_id = models.ImageField(upload_to='patients/', blank=True, null=True)

    def __str__(self):
        return f"{self.prenom} {self.nom}"

# 5.3 Dossiers Médicaux
class DossierMedical(models.Model):
    patient = models.OneToOneField(Patient, on_delete=models.CASCADE)
    allergies = models.TextField(blank=True)
    antecedents = models.TextField(blank=True)
    vaccins = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

# 5.4 Rendez-vous
class RendezVous(models.Model):
    STATUS_CHOICES = [('PLANIFIE', 'Planifié'), ('CONFIRME', 'Confirmé'), ('TERMINE', 'Terminé'), ('ANNULE', 'Annulé'), ('NOSHOW', 'No-show')]
    TYPE_CHOICES = [('CONSULTATION', 'Consultation'), ('URGENCE', 'Urgence')]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    medecin = models.ForeignKey(Medecin, on_delete=models.CASCADE)
    date_heure = models.DateTimeField()
    duree = models.PositiveIntegerField(default=30)  # minutes
    motif = models.TextField()
    type_rdv = models.CharField(max_length=20, choices=TYPE_CHOICES, default='CONSULTATION')
    statut = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PLANIFIE')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient} - Dr. {self.medecin.user.last_name} - {self.date_heure}"

# 5.5 Consultation
class Consultation(models.Model):
    rendez_vous = models.OneToOneField(RendezVous, on_delete=models.CASCADE)
    symptomes = models.TextField()
    diagnostic = models.TextField()
    prescription = models.TextField(blank=True)
    pieces_jointes = models.FileField(upload_to='consultations/', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

# 5.5 Facturation
class Facture(models.Model):
    STATUT_PAIEMENT = [('IMPAYEE', 'Impayée'), ('PAYEE', 'Payée')]
    # Optionally link facture directly to a patient (independent from a RDV)
    patient = models.ForeignKey(Patient, on_delete=models.SET_NULL, null=True, blank=True, related_name='factures')
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    statut_paiement = models.CharField(max_length=20, choices=STATUT_PAIEMENT, default='IMPAYEE')
    date_emission = models.DateField(auto_now_add=True)
    date_paiement = models.DateField(null=True, blank=True)

# 5.6 Notifications
class Notification(models.Model):
    TYPE_CHOICES = [('RDV', 'Rendez-vous'), ('FACTURE', 'Facture'), ('ALERTE', 'Alerte')]
    destinataire = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    type_notification = models.CharField(max_length=20, choices=TYPE_CHOICES)
    message = models.TextField()
    date_envoi = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)

# 5.6 Messages internes
class Message(models.Model):
    expediteur = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='envoyes')
    destinataire = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='recus')
    contenu = models.TextField()
    date_envoi = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)