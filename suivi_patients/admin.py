from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    CustomUser, Medecin, Patient, DossierMedical,
    RendezVous, Consultation, Facture,
    Notification, Message
)

# ==================== CustomUser ====================
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'telephone', 'is_active')
    list_filter = ('role', 'is_staff', 'is_superuser', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'telephone')
    ordering = ('-date_joined',)
    fieldsets = UserAdmin.fieldsets + (
        ('Infos Clinique', {'fields': ('role', 'telephone', 'photo')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Infos Clinique', {'fields': ('role', 'telephone', 'photo')}),
    )

# ==================== Médecin ====================
@admin.register(Medecin)
class MedecinAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialite', 'get_horaires')
    search_fields = ('user__username', 'user__last_name', 'user__first_name', 'specialite')
    raw_id_fields = ('user',)
    def get_horaires(self, obj):
        return str(obj.horaires)[:100]
    get_horaires.short_description = 'Horaires'

# ==================== Patient ====================
@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prenom', 'date_naissance', 'numero_assurance', 'telephone')
    search_fields = ('nom', 'prenom', 'numero_assurance', 'telephone')
    list_filter = ('genre', 'groupe_sanguin')
    date_hierarchy = 'date_naissance'

# ==================== Dossier Médical ====================
@admin.register(DossierMedical)
class DossierMedicalAdmin(admin.ModelAdmin):
    list_display = ('patient', 'updated_at', 'allergies_preview')
    search_fields = ('patient__nom', 'patient__prenom', 'allergies', 'antecedents')
    readonly_fields = ('created_at', 'updated_at')
    def allergies_preview(self, obj):
        return obj.allergies[:50] + '...' if len(obj.allergies) > 50 else obj.allergies
    allergies_preview.short_description = 'Allergies'

# ==================== Rendez-vous ====================
@admin.register(RendezVous)
class RendezVousAdmin(admin.ModelAdmin):
    list_display = ('patient', 'medecin', 'date_heure', 'duree', 'type_rdv', 'statut')
    list_filter = ('statut', 'type_rdv', 'date_heure', 'medecin__specialite')
    search_fields = ('patient__nom', 'patient__prenom', 'medecin__user__last_name')
    raw_id_fields = ('patient', 'medecin')
    date_hierarchy = 'date_heure'

# ==================== Consultation ====================
@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ('rendez_vous', 'get_patient', 'get_medecin', 'created_at')
    search_fields = ('rendez_vous__patient__nom', 'rendez_vous__medecin__user__last_name')
    raw_id_fields = ('rendez_vous',)
    readonly_fields = ('created_at',)

    def get_patient(self, obj):
        return obj.rendez_vous.patient
    get_patient.short_description = 'Patient'

    def get_medecin(self, obj):
        return obj.rendez_vous.medecin
    get_medecin.short_description = 'Médecin'

# ==================== Facture ====================
@admin.register(Facture)
class FactureAdmin(admin.ModelAdmin):
    list_display = ('get_patient', 'montant', 'statut_paiement', 'date_emission', 'date_paiement')
    list_filter = ('statut_paiement', 'date_emission')
    search_fields = ('patient__nom', 'patient__prenom')
    raw_id_fields = ('patient',)

    def get_patient(self, obj):
        return obj.patient or (obj.rendez_vous.patient if getattr(obj, 'rendez_vous', None) else None)
    get_patient.short_description = 'Patient'

# ==================== Notification ====================
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('destinataire', 'type_notification', 'message_preview', 'date_envoi', 'lu')
    list_filter = ('type_notification', 'lu', 'date_envoi')
    search_fields = ('destinataire__username', 'message')
    readonly_fields = ('date_envoi',)

    def message_preview(self, obj):
        return obj.message[:70] + '...' if len(obj.message) > 70 else obj.message
    message_preview.short_description = 'Message'

# ==================== Message ====================
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('expediteur', 'destinataire', 'contenu_preview', 'date_envoi', 'lu')
    list_filter = ('lu', 'date_envoi')
    search_fields = ('expediteur__username', 'destinataire__username', 'contenu')
    readonly_fields = ('date_envoi',)

    def contenu_preview(self, obj):
        return obj.contenu[:70] + '...' if len(obj.contenu) > 70 else obj.contenu
    contenu_preview.short_description = 'Contenu'