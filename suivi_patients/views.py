import json
from datetime import datetime, timedelta, date

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, OuterRef, Q, Subquery, Sum
from django.http import Http404, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone

from .forms import (DossierForm, FactureForm, PatientForm, RendezVousForm,
                    UserProfileForm)
from .models import (Consultation, CustomUser, DossierMedical, Facture,
                     Medecin, Message, Notification, Patient, RendezVous)

@login_required
def dashboard(request):
    today = date.today()

    patient_count = Patient.objects.count()
    rdv_today = RendezVous.objects.filter(date_heure__date=today)
    rdv_today_count = rdv_today.count()
    rdv_today_pending_count = rdv_today.filter(statut='PLANIFIE').count()
    consultations_today_count = RendezVous.objects.filter(date_heure__date=today, statut='TERMINE').count()
    urgences_today_count = RendezVous.objects.filter(date_heure__date=today, type_rdv='URGENCE').count()
    messages_count = Message.objects.filter(lu=False).count()


    # Fetch data for the modal dropdowns
    patients = Patient.objects.all().order_by('nom', 'prenom')
    medecins = Medecin.objects.select_related('user').all().order_by('user__last_name')

    context = {
        'patient_count': patient_count,
        'rdv_today_count': rdv_today_count,
        'rdv_today_pending_count': rdv_today_pending_count,
        'consultations_today_count': consultations_today_count,
        'urgences_today_count': urgences_today_count,
        'patients': patients,
        'medecins': medecins,
        'messages_count' : messages_count,

    }
    return render(request, 'dashboard.html', context)

@login_required
def profile(request):
    """Displays the user's profile page."""
    user = request.user
    photo_url = None
    if user.photo:
        photo_url = user.photo.url
    
    context = {'photo_url': photo_url}
    return render(request, 'profile.html', context)

@login_required
def edit_profile(request, pk=None):
    if pk is None:
        pk = request.user.pk
    user = get_object_or_404(CustomUser, pk=pk)
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            return redirect(reverse('profile'))  # Redirect to the profile page
    else:
        form = UserProfileForm(instance=user)
    return render(request, 'edit_profile.html', {'form': form})


# This is a placeholder for your existing patient_list view
@login_required
def patient_list(request):
    # Order patients by most recent first. Use '-id' as a proxy for creation order.
    patients = Patient.objects.all().order_by('-id')
    total_patients = Patient.objects.count()
    patients_with_dossier_count = DossierMedical.objects.count()
    thirty_days_ago = timezone.now() - timedelta(days=30)
    new_patients_30d = DossierMedical.objects.filter(created_at__gte=thirty_days_ago).count()
    return render(
        request,
        'patients/list.html',
        {
            'patients': patients,
            'total_patients': total_patients,
            'patients_with_dossier_count': patients_with_dossier_count,
            'new_patients_30d': new_patients_30d,
        }
    )

@login_required
def patient_create(request):
    if request.method == 'POST':
        form = PatientForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patient ajouté avec succès.')
            return redirect('patient_list')
        else:
            messages.error(request, 'Veuillez corriger les erreurs ci-dessous.')
    else:
        form = PatientForm()
    return render(request, 'patients/create.html', {'form': form})

@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    return render(request, 'patients/detail.html', {'patient': patient})


@login_required
def patient_update(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    # Only admins or secretaires (staff) may update patients
    if not (request.user.is_staff or getattr(request.user, 'role', None) in ('ADMIN', 'SECRETAIRE')):
        return HttpResponseForbidden('Vous n\'êtes pas autorisé à modifier ce patient.')
    if request.method == 'POST':
        form = PatientForm(request.POST, request.FILES, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patient mis à jour avec succès.')
            return redirect('patient_detail', pk=patient.pk)
        else:
            messages.error(request, 'Veuillez corriger les erreurs ci-dessous.')
    else:
        form = PatientForm(instance=patient)
    return render(request, 'patients/form.html', {'form': form, 'patient': patient})


@login_required
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    # Only admins or secretaires may delete patients
    if not (request.user.is_staff or getattr(request.user, 'role', None) in ('ADMIN', 'SECRETAIRE')):
        return HttpResponseForbidden('Vous n\'êtes pas autorisé à supprimer ce patient.')
    if request.method == 'POST':
        patient.delete()
        messages.success(request, 'Patient supprimé avec succès.')
        return redirect('patient_list')
    return render(request, 'patients/confirm_delete.html', {'patient': patient})


# This is a placeholder for your existing rdv_list view
@login_required
def rdv_list(request):
    status_choices = RendezVous.STATUS_CHOICES
    current_status = request.GET.get('statut')

    rdvs = RendezVous.objects.select_related('patient', 'medecin__user').order_by('-date_heure')

    if current_status:
        rdvs = rdvs.filter(statut=current_status)

    context = {'rdvs': rdvs, 'status_choices': status_choices, 'current_status': current_status}
    return render(request, 'rdv/list.html', context)

@login_required
def rdv_calendar(request):
    """Displays the appointment calendar and provides data for the creation modal."""
    patients = Patient.objects.all().order_by('nom', 'prenom')
    medecins = Medecin.objects.select_related('user').all().order_by('user__last_name')
    context = {
        'patients': patients, 
        'medecins': medecins
    }
    return render(request, 'rdv/calendar.html', context)

@login_required
def rdv_create(request):
    if request.method == 'POST' and request.headers.get('Content-Type') == 'application/json':
        try:
            data = json.loads(request.body)
            form = RendezVousForm(data)
            if form.is_valid():
                form.save()
                return JsonResponse({'status': 'success'})
            else:
                return JsonResponse({'status': 'error', 'errors': form.errors}, status=400)
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)

    if request.method == 'POST':
        form = RendezVousForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Rendez-vous ajouté avec succès.')
            return redirect('rdv_list')
    else:
        form = RendezVousForm()
    return render(request, 'rdv/form.html', {'form': form})

@login_required
def rdv_detail(request, pk):
    rdv = get_object_or_404(RendezVous, pk=pk)
    return render(request, 'rdv/detail.html', {'rdv': rdv})

@login_required
def rdv_update(request, pk):
    rdv = get_object_or_404(RendezVous, pk=pk)
    # Only staff, secretaries, or the assigned medecin can update
    allowed = request.user.is_staff or getattr(request.user, 'role', None) in ('SECRETAIRE',)
    med_user = getattr(rdv.medecin, 'user', None)
    if med_user and med_user == request.user:
        allowed = True
    if not allowed:
        return HttpResponseForbidden('Vous n\'êtes pas autorisé à modifier ce rendez-vous.')
    if request.method == 'POST':
        form = RendezVousForm(request.POST, instance=rdv)
        if form.is_valid():
            form.save()
            messages.success(request, 'Rendez-vous mis à jour avec succès.')
            return redirect('rdv_list')
        else:
            messages.error(request, 'Veuillez corriger les erreurs ci-dessous.')
    else:
        form = RendezVousForm(instance=rdv)
    return render(request, 'rdv/form.html', {'form': form, 'rdv': rdv})

@login_required
def rdv_delete(request, pk):
    rdv = get_object_or_404(RendezVous, pk=pk)
    # Only staff, secretaries, or assigned medecin can delete
    allowed = request.user.is_staff or getattr(request.user, 'role', None) in ('SECRETAIRE',)
    med_user = getattr(rdv.medecin, 'user', None)
    if med_user and med_user == request.user:
        allowed = True
    if not allowed:
        return HttpResponseForbidden('Vous n\'êtes pas autorisé à supprimer ce rendez-vous.')
    if request.method == 'POST':
        rdv.delete()
        messages.success(request, 'Rendez-vous supprimé avec succès.')
        return redirect('rdv_list')
    return render(request, 'rdv/confirm_delete.html', {'rdv': rdv})

# This is a placeholder for your existing dossier_list view
@login_required
def dossier_list(request):
    # Annotate latest consultation date per dossier (via patient -> rendez_vous -> consultation)
    latest_consultation_subq = (
        Consultation.objects
        .filter(rendez_vous__patient=OuterRef('patient'))
        .order_by('-created_at')
        .values('created_at')[:1]
    )
    dossiers = DossierMedical.objects.all().annotate(
        derniere_consultation=Subquery(latest_consultation_subq)
    )

    total_dossiers = DossierMedical.objects.count()
    dossiers_with_allergies = DossierMedical.objects.filter(allergies__isnull=False).exclude(allergies__exact='').count()
    thirty_days_ago = timezone.now() - timedelta(days=30)
    consultations_last_30d = Consultation.objects.filter(created_at__gte=thirty_days_ago).count()

    return render(
        request,
        'dossiers/list.html',
        {
            'dossiers': dossiers,
            'total_dossiers': total_dossiers,
            'dossiers_with_allergies': dossiers_with_allergies,
            'consultations_last_30d': consultations_last_30d,
        }
    )

@login_required
def dossier_detail(request, pk):
    dossier = get_object_or_404(DossierMedical, pk=pk)
    # Get consultations related to the patient of this dossier
    # A consultation is linked to a RendezVous, which is linked to the patient
    consultations = Consultation.objects.filter(rendez_vous__patient=dossier.patient).order_by('-created_at')
    
    context = {
        'dossier': dossier,
        'consultations': consultations
    }
    return render(request, 'dossiers/detail.html', context)


@login_required
def dossier_update(request, pk):
    dossier = get_object_or_404(DossierMedical, pk=pk)
    if request.method == 'POST':
        form = DossierForm(request.POST, instance=dossier)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dossier médical mis à jour avec succès.')
            return redirect('dossier_detail', pk=dossier.pk)
        else:
            messages.error(request, 'Veuillez corriger les erreurs ci-dessous.')
    else:
        form = DossierForm(instance=dossier)
    return render(request, 'dossiers/form.html', {'form': form, 'dossier': dossier})


@login_required
def dossier_delete(request, pk):
    dossier = get_object_or_404(DossierMedical, pk=pk)
    if request.method == 'POST':
        # careful: deleting a dossier should not delete the patient
        dossier.delete()
        messages.success(request, 'Dossier médical supprimé avec succès.')
        return redirect('dossier_list')
    return render(request, 'dossiers/confirm_delete.html', {'dossier': dossier})

@login_required
def rdv_events(request):
    start = request.GET.get('start')
    end = request.GET.get('end')
    
    # Convert start and end dates to datetime objects
    start_date = datetime.fromisoformat(start.replace('Z', '+00:00'))
    end_date = datetime.fromisoformat(end.replace('Z', '+00:00'))

    # Filter appointments within the date range and exclude finished or cancelled ones
    appointments = RendezVous.objects.filter(date_heure__range=[start_date, end_date]).exclude(statut__in=['TERMINE', 'ANNULE'])

    events = []
    for rdv in appointments:
        events.append({
            'id': rdv.id,
            'title': f"{rdv.patient.prenom} {rdv.patient.nom} - {rdv.medecin.user.get_full_name()}",
            'start': rdv.date_heure.isoformat(),
            'end': (rdv.date_heure + timedelta(minutes=rdv.duree)).isoformat(),
            'color': {
                'PLANIFIE': '#0077B6',    # Primary
                'CONFIRME': '#06D6A0',    # Secondary
                'TERMINE': '#10B981',     # Success (Green)
                'ANNULE': '#EF4444',      # Error (Red)
            }.get(rdv.statut, '#F59E0B'), # Warning (Amber) for others
            'extendedProps': {
                'motif': rdv.motif,
                'statut': rdv.get_statut_display(),
            }
        })

    return JsonResponse(events, safe=False)


@login_required
def notifications_view(request):
    """
    Displays the list of notifications for the current user and
    provides a form for staff to send new notifications.
    """
    # Mark notifications as read when the user visits the page
    notifs = Notification.objects.filter(destinataire=request.user).order_by('-date_envoi')
    
    today = timezone.now().date()
    today_notifications_count = notifs.filter(date_envoi__date=today).count()

    context = {
        'notifications': notifs,
        'today_notifications_count': today_notifications_count,
    }

    # For staff, also provide the list of all users for the sender modal
    if request.user.is_staff:
        context['all_users'] = CustomUser.objects.all().order_by('username')

    # Mark unread notifications as read
    Notification.objects.filter(destinataire=request.user, lu=False).update(lu=True)

    return render(request, 'notifications/list.html', context)


@login_required
@user_passes_test(lambda u: u.is_staff, login_url=reverse_lazy('dashboard'))
def send_notification_view(request):
    """
    Handles the POST request to create and send a notification.
    """
    if request.method == 'POST':
        try:
            destinataire_id = request.POST.get('destinataire')
            type_notification = request.POST.get('type_notification')
            message = request.POST.get('message')

            if not all([destinataire_id, type_notification, message]):
                messages.error(request, 'Tous les champs sont requis.')
                return redirect('notifications')

            destinataire = get_object_or_404(CustomUser, id=destinataire_id)
            
            Notification.objects.create(
                destinataire=destinataire,
                type_notification=type_notification,
                message=message
            )
            messages.success(request, f'Notification envoyée avec succès à {destinataire.username}.')
        
        except Exception as e:
            messages.error(request, f'Une erreur est survenue: {e}')
    
    return redirect('notifications')

@login_required
def rdv_update_ajax(request, pk):
    """Handles AJAX requests to update an existing appointment."""
    rdv = get_object_or_404(RendezVous, pk=pk)
    if request.method != 'POST' or request.headers.get('Content-Type') != 'application/json':
        return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)

    try:
        data = json.loads(request.body)
        form = RendezVousForm(data, instance=rdv)
        if form.is_valid():
            form.save()
            return JsonResponse({'status': 'ok'})
        else:
            return JsonResponse({'status': 'error', 'errors': form.errors}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)

@login_required
def rdv_details_json(request, pk):
    """Returns appointment details as JSON for modal pre-filling."""
    try:
        rdv = get_object_or_404(RendezVous, pk=pk)
        data = {
            'id': rdv.id,
            'patient_id': rdv.patient_id,
            'medecin_id': rdv.medecin_id,
            'date_heure': rdv.date_heure.isoformat(),
            'duree': rdv.duree,
            'motif': rdv.motif,
            'type_rdv': rdv.type_rdv,
        }
        return JsonResponse(data)
    except Http404:
        return JsonResponse({'error': 'Rendez-vous non trouvé'}, status=404)

@login_required
def rdv_update_status_ajax(request, pk):
    """Handles AJAX requests to update the status of an appointment."""
    rdv = get_object_or_404(RendezVous, pk=pk)
    if request.method == 'POST' and request.headers.get('Content-Type') == 'application/json':
        try:
            data = json.loads(request.body)
            new_status = data.get('statut')
            if new_status in [choice[0] for choice in RendezVous.STATUS_CHOICES]:
                rdv.statut = new_status
                rdv.save()
                return JsonResponse({'status': 'success', 'rdvId': rdv.id})
            else:
                return JsonResponse({'status': 'error', 'message': 'Invalid status'}, status=400)
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)

# ==================== facture (Facture) Views ====================

@login_required
def facture_list(request):
    """Displays a list of all factures."""
    factures = Facture.objects.select_related('patient').order_by('-date_emission')
    paid_count = Facture.objects.filter(statut_paiement='PAYEE').count()
    unpaid_count = Facture.objects.filter(statut_paiement='IMPAYEE').count()
    total_amount = Facture.objects.aggregate(total=Sum('montant')).get('total') or 0
    return render(
        request,
        'factures/list.html',
        {
            'factures': factures,
            'paid_count': paid_count,
            'unpaid_count': unpaid_count,
            'total_amount': total_amount,
        }
    )

@login_required
def facture_detail(request, pk):
    """Displays the details of a specific facture."""
    facture = get_object_or_404(Facture, pk=pk)
    return render(request, 'factures/detail.html', {'facture': facture})

@login_required
def facture_create(request):
    """Handles the creation of a new facture."""
    if request.method == 'POST':
        form = FactureForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Facture créée avec succès.')
            return redirect('facture_list')
    else:
        form = FactureForm()
    return render(request, 'factures/form.html', {'form': form})

@login_required
def facture_update(request, pk):
    """Handles updating an existing facture."""
    facture = get_object_or_404(Facture, pk=pk)
    # Only staff may update factures
    if not request.user.is_staff:
        return HttpResponseForbidden('Vous n\'êtes pas autorisé à modifier cette facture.')
    if request.method == 'POST':
        form = FactureForm(request.POST, instance=facture)
        if form.is_valid():
            form.save()
            messages.success(request, 'Facture mise à jour avec succès.')
            return redirect('facture_list')
    else:
        form = FactureForm(instance=facture)
    return render(request, 'factures/form.html', {'form': form, 'facture': facture})

@login_required
def facture_delete(request, pk):
    """Handles deleting a facture."""
    facture = get_object_or_404(Facture, pk=pk)
    # Only staff may delete factures
    if not request.user.is_staff:
        return HttpResponseForbidden('Vous n\'êtes pas autorisé à supprimer cette facture.')
    if request.method == 'POST':
        facture.delete()
        messages.success(request, 'Facture supprimée avec succès.')
        return redirect('facture_list')
    return render(request, 'factures/confirm_delete.html', {'facture': facture})

@login_required
def facture_update_status_ajax(request, pk):
    """Handles AJAX requests to toggle the payment status of a facture."""
    facture = get_object_or_404(Facture, pk=pk)
    if not request.user.is_staff:
        return JsonResponse({'status': 'error', 'message': 'Permission denied'}, status=403)
    
    if request.method == 'POST':
        # Toggle status
        if facture.statut_paiement == 'PAYEE':
            facture.statut_paiement = 'IMPAYEE'
            facture.date_paiement = None
        else:
            facture.statut_paiement = 'PAYEE'
            facture.date_paiement = date.today()
        
        facture.save()
        
        return JsonResponse({
            'status': 'success',
            'factureId': facture.id,
            'newState': facture.statut_paiement,
            'newStateDisplay': facture.get_statut_paiement_display()
        })
        
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)







# ==================== Messagerie (Message) Views ====================

@login_required
def message_user_list(request):
    """Displays a list of users to start a conversation with."""
    # Subquery to count unread messages for each user from the current user's perspective
    unread_counts = Message.objects.filter(
        expediteur=OuterRef('pk'),
        destinataire=request.user,
        lu=False
    ).values('expediteur').annotate(count=Count('id')).values('count')

    # Annotate the unread count to each user
    users_with_counts = CustomUser.objects.exclude(id=request.user.id).annotate(
        unread_count=Subquery(unread_counts)
    ).order_by('first_name', 'last_name')

    # Filter users with unread messages
    #users_with_count = users_with_counts.filter(unread_count__gt=1), , 'users_with_count': users_with_count

    return render(request, 'messages/user_list.html', {'users_with_counts': users_with_counts})

@login_required
def chat_room(request, user_id):
    """Displays the chat room with a specific user."""
    other_user = get_object_or_404(CustomUser, id=user_id)
    
    # Fetch messages between the logged-in user and the other user
    messages = Message.objects.filter(
        (Q(expediteur=request.user) & Q(destinataire=other_user)) |
        (Q(expediteur=other_user) & Q(destinataire=request.user))
    ).order_by('date_envoi')


    other_user_messages_count = Message.objects.filter(
        (Q(expediteur=request.user) & Q(destinataire=other_user)) |
        (Q(expediteur=other_user) & Q(destinataire=request.user)),
        lu=False
    ).order_by('date_envoi')




    # Mark messages from the other user as read
    messages.filter(expediteur=other_user, lu=False).update(lu=True)

    context = {
        'other_user': other_user,
        'messages': messages,
        'other_user_messages_count' : other_user_messages_count
    }
    return render(request, 'messages/chat_room.html', context)

@login_required
def send_message_ajax(request):
    """Handles AJAX request to send a message."""
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'error': 'Invalid request method'}, status=405)

    try:
        destinataire_id = request.POST.get('destinataire')
        contenu = request.POST.get('contenu')

        if not all([destinataire_id, contenu]):
            return JsonResponse({'status': 'error', 'error': 'Missing data'}, status=400)

        destinataire = get_object_or_404(CustomUser, id=destinataire_id)
        message = Message.objects.create(expediteur=request.user, destinataire=destinataire, contenu=contenu)
        
        return JsonResponse({'status': 'success', 'message': {'contenu': message.contenu, 'date_envoi': message.date_envoi.isoformat()}})
    except Exception as e:
        return JsonResponse({'status': 'error', 'error': str(e)}, status=500)


@login_required
def message_delete(request, pk):
    try:
        msg = get_object_or_404(Message, pk=pk)
        if msg.expediteur != request.user:
            return JsonResponse({'status': 'error', 'error': 'Permission denied'}, status=403)
        if request.method == 'POST':
            msg.delete()
            return JsonResponse({'status': 'ok'})
        return JsonResponse({'status': 'error', 'error': 'Invalid method'}, status=405)
    except Exception as e:
        return JsonResponse({'status': 'error', 'error': str(e)}, status=500)
