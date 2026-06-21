from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Notification
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .models import RendezVous, Message, Facture, CustomUser, Patient, DossierMedical


@receiver(post_save, sender=Notification)
def notification_created(sender, instance, created, **kwargs):
    if not created:
        return
    channel_layer = get_channel_layer()
    group_name = f'user_{instance.destinataire_id}'
    data = {
        'id': instance.id,
        'type': instance.type_notification,
        'message': instance.message,
        'date_envoi': instance.date_envoi.isoformat(),
    }
    # send to group
    try:
        async_to_sync(channel_layer.group_send)(
            group_name,
            {
                'type': 'notify',
                'data': data,
            }
        )
    except Exception:
        # fail silently in signal
        pass


# Automatic notifications for important model events
@receiver(post_save, sender=RendezVous)
def rendezvous_handler(sender, instance, created, **kwargs):
    try:
        if created:
            # Notify the assigned medecin (user)
            med_user = getattr(instance.medecin, 'user', None)
            if med_user:
                Notification.objects.create(
                    destinataire=med_user,
                    type_notification='RDV',
                    message=f"Nouveau rendez-vous : {instance.patient.prenom} {instance.patient.nom} le {instance.date_heure.strftime('%d/%m/%Y %H:%M')}"
                )
        else:
            # On update, send a generic update notification to medecin
            med_user = getattr(instance.medecin, 'user', None)
            if med_user:
                Notification.objects.create(
                    destinataire=med_user,
                    type_notification='RDV',
                    message=f"Rendez-vous mis à jour : {instance.patient.prenom} {instance.patient.nom} - statut {instance.get_statut_display()}"
                )
    except Exception:
        pass


@receiver(post_save, sender=Message)
def message_handler(sender, instance, created, **kwargs):
    try:
        if created:
            # Notify the destinataire user about new message
            Notification.objects.create(
                destinataire=instance.destinataire,
                type_notification='ALERTE',
                message=f"Nouveau message de {instance.expediteur.get_full_name() or instance.expediteur.username} : {instance.contenu[:120]}"
            )
    except Exception:
        pass


@receiver(post_save, sender=Facture)
def facture_handler(sender, instance, created, **kwargs):
    try:
        if created:
            # Notify all staff users that a new facture was created
            staff_users = CustomUser.objects.filter(is_staff=True)
            for u in staff_users:
                # Prefer patient info if available, otherwise reference rendez-vous id
                if getattr(instance, 'patient', None):
                    patient = instance.patient
                    message = f"Nouvelle facture émise pour {patient.prenom} {patient.nom} - Montant: {instance.montant}"
                else:
                    message = f"Nouvelle facture émise - Montant: {instance.montant}"

                Notification.objects.create(
                    destinataire=u,
                    type_notification='FACTURE',
                    message=message
                )
        else:
            # On update (p.ex. paiement), notify staff
            staff_users = CustomUser.objects.filter(is_staff=True)
            for u in staff_users:
                Notification.objects.create(
                    destinataire=u,
                    type_notification='FACTURE',
                    message=f"Facture mise à jour (#{instance.pk}) - Statut: {instance.statut_paiement}"
                )
    except Exception:
        pass


# Auto-create DossierMedical when a Patient is created
@receiver(post_save, sender=Patient)
def patient_create_dossier(sender, instance, created, **kwargs):
    try:
        if created:
            # create dossier if not exists
            DossierMedical.objects.get_or_create(patient=instance)
    except Exception:
        pass
