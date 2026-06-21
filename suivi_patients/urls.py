from django.urls import path
from . import views

urlpatterns = [
    # Existing URLs

    #dashboard
    path('', views.dashboard, name='dashboard'),

    #profile
    path('profile/', views.profile, name='profile'),
    path('edit_profil/',views.edit_profile, name='edit_profile'),

    #patients
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/create/', views.patient_create, name='patient_create'),
    path('patients/<int:pk>/', views.patient_detail, name='patient_detail'),
    path('patients/<int:pk>/update/', views.patient_update, name='patient_update'),
    path('patients/<int:pk>/delete/', views.patient_delete, name='patient_delete'),

    #rendez-vous
    path('rendez-vous/list/', views.rdv_list, name='rdv_list'),
    path('rendez-vous/calendar/', views.rdv_calendar, name='rdv_calendar'),
    path('rendez-vous/<int:pk>/', views.rdv_detail, name='rdv_detail'),
    path('rendez-vous/create/', views.rdv_create, name='rdv_create'),
    path('rendez-vous/create_ajax/', views.rdv_create, name='rdv_create_ajax'),
    path('rendez-vous/<int:pk>/update/', views.rdv_update, name='rdv_update'),
    path('rendez-vous/<int:pk>/delete/', views.rdv_delete, name='rdv_delete'),
    path('rendez-vous/events/', views.rdv_events, name='rdv_events'),
    path('rendez-vous/<int:pk>/update_ajax/', views.rdv_update_ajax, name='rdv_update_ajax'),
    path('rendez-vous/<int:pk>/details/', views.rdv_details_json, name='rdv_details_json'),
    path('rendez-vous/<int:pk>/update_status_ajax/', views.rdv_update_status_ajax, name='rdv_update_status_ajax'),

    #dossier medicaux
    path('dossiers/', views.dossier_list, name='dossier_list'),
    path('dossiers/<int:pk>/', views.dossier_detail, name='dossier_detail'),
    path('dossiers/<int:pk>/update/', views.dossier_update, name='dossier_update'),
    path('dossiers/<int:pk>/delete/', views.dossier_delete, name='dossier_delete'),


    #facture
    path('facture/', views.facture_list, name='facture_list'),
    path('facture/create/', views.facture_create, name='facture_create'),
    path('facture/<int:pk>/', views.facture_detail, name='facture_detail'),
    path('facture/<int:pk>/update/', views.facture_update, name='facture_update'),
    path('facture/<int:pk>/delete/', views.facture_delete, name='facture_delete'),
    path('facture/<int:pk>/update_status_ajax/', views.facture_update_status_ajax, name='facture_update_status_ajax'),



    # Notification URLs
    path('notifications/', views.notifications_view, name='notifications'),
    path('notifications/send/', views.send_notification_view, name='send_notification'),


        # Messaging URLs
    path('messages/', views.message_user_list, name='message_user_list'),
    path('messages/chat/<int:user_id>/', views.chat_room, name='chat_room'),
    path('messages/send_ajax/', views.send_message_ajax, name='send_message_ajax'),
    path('messages/<int:pk>/delete/', views.message_delete, name='message_delete'),
]
