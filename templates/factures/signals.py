from django.db.models.signals import post_save
from django.dispatch import receiver
from suivi_patients.models import RendezVous, Facture

@receiver(post_save, sender=RendezVous)
def create_facture_for_rendezvous(sender, instance, created, **kwargs):
    """
    Automatically create an invoice with a default amount of 0 for each new appointment.
    """
    if created:
        # Create a facture linked to the patient of the rendez-vous
        Facture.objects.create(patient=instance.patient, montant=0)