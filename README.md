# Documentation du Projet : Clinique Perle du Nord

## 1. Introduction

Ce document détaille l'architecture, les fonctionnalités et la structure du projet "Clinique Perle du Nord", une application web de gestion de patients conçue pour optimiser le suivi médical au sein d'un établissement de santé. Développée avec le framework Django, l'application offre une plateforme centralisée et sécurisée pour la gestion des dossiers patients, la planification des rendez-vous, la facturation et la communication interne.

L'objectif principal est de fournir un outil robuste et intuitif pour le personnel médical (médecins, secrétaires, infirmiers) afin de remplacer les processus manuels, de réduire les erreurs et d'améliorer l'efficacité des soins.

## 2. Technologies et Dépendances

Le projet repose sur les technologies suivantes :

-   **Backend**: Python 3, Django 4+
-   **Frontend**: HTML5, CSS3, JavaScript, DaisyUI, FontAwesome
-   **Base de données**: SQLite 3 (par défaut pour le développement)
-   **Communication temps réel**: Django Channels pour les WebSockets
-   **Dépendances Python clés**:
    -   `django`: Le framework web principal.
    -   `channels`: Pour la gestion des WebSockets (notifications et chat en temps réel).
    -   `django-crispy-forms`: Pour un rendu élégant des formulaires.
    -   `django-jazzmin`: Pour une interface d'administration améliorée.

La liste complète des dépendances se trouve dans le fichier `requirements.txt`.

## 3. Structure du Projet

Le projet est organisé autour d'une structure Django standard, avec une application principale `suivi_patients` qui contient le cœur de la logique métier.

```
clinique_perle_du_nord/
├── clinique_perle_du_nord/      # Fichiers de configuration du projet Django
│   ├── settings.py          # Paramètres du projet (apps, BDD, etc.)
│   ├── urls.py              # URLs du projet principal
│   └── asgi.py              # Point d'entrée pour les serveurs ASGI (Channels)
├── suivi_patients/              # Application principale
│   ├── models.py            # Modèles de la base de données (schéma)
│   ├── views.py             # Logique métier (contrôleurs)
│   ├── urls.py              # URLs spécifiques à l'application
│   ├── forms.py             # Formulaires Django pour la validation des données
│   ├── consumers.py         # Logique pour les WebSockets (Django Channels)
│   ├── admin.py             # Configuration de l'interface d'administration
│   ├── static/              # Fichiers statiques (CSS, JS, images)
│   └── templates/           # Templates HTML
├── db.sqlite3                   # Base de données
└── manage.py                    # Utilitaire de gestion Django
```

## 4. Modèles de Données (Schema de la BDD)

La structure de la base de données est définie dans `suivi_patients/models.py`. Les modèles principaux sont :

-   **`CustomUser`**: Hérite du modèle d'utilisateur de Django et y ajoute des champs personnalisés comme le `role` (Admin, Médecin, Secrétaire, Infirmier) et le `telephone`. Ce modèle est central pour la gestion des droits d'accès (RBAC).
-   **`Patient`**: Contient les informations démographiques des patients (nom, date de naissance, contact, etc.).
-   **`DossierMedical`**: Lié en `OneToOne` avec un `Patient`, il centralise les informations médicales (groupe sanguin, allergies, antécédents).
-   **`RendezVous`**: Modélise un rendez-vous avec un patient, un médecin, une date et un statut (confirmé, annulé).
-   **`Consultation`**: Contient les détails d'une consultation (notes du médecin, diagnostic, traitement) et est liée à un `RendezVous`.
-   **`Facture`**: Générée pour un patient, elle contient les détails des services et le statut du paiement.
-   **`Notification`** et **`Message`**: Modèles utilisés pour le système de notifications et la messagerie interne en temps réel.

## 5. Fonctionnalités Clés

### a. Gestion des Utilisateurs et Authentification
-   Système de connexion sécurisé basé sur les sessions Django.
-   Gestion des rôles (`Admin`, `Médecin`, `Secrétaire`, `Infirmier`) avec des permissions distinctes appliquées dans les vues.
-   Les utilisateurs peuvent modifier leur propre profil.

### b. Gestion des Patients (CRUD)
-   Création, lecture, mise à jour et suppression des fiches patients.
-   Chaque patient dispose d'un dossier médical unique.
-   Vue détaillée pour chaque patient affichant toutes les informations pertinentes (consultations, rendez-vous, factures).

### c. Système de Rendez-vous
-   Vue calendrier interactive (`fullcalendar.min.js`) permettant de visualiser et de gérer les rendez-vous.
-   Création et modification de rendez-vous via des requêtes AJAX, offrant une expérience utilisateur fluide sans rechargement de page.
-   Liste des rendez-vous à venir et passés.

### d. Flux de Travail Médical
1.  Une `Secrétaire` ou un `Admin` crée un `RendezVous`.
2.  Le `Médecin` est notifié du nouveau rendez-vous.
3.  Lors du rendez-vous, le `Médecin` effectue une `Consultation` et remplit les notes médicales.
4.  Le système enregistre la consultation, qui est ensuite visible dans le dossier du patient.

### e. Facturation
-   Création de factures pour les patients.
-   Suivi du statut de paiement (`Payé`, `Non Payé`).

### f. Communication en Temps Réel
-   **Notifications**: Le système envoie des notifications en temps réel (via WebSockets) pour des événements clés (ex: nouveau rendez-vous, nouveau message). Un `NotificationConsumer` gère la logique côté serveur.
-   **Messagerie Interne**: Une salle de chat permet aux utilisateurs connectés de communiquer directement entre eux.

## 6. Exécution du Projet

Pour lancer le projet en local, suivez ces étapes :

1.  **Cloner le dépôt** (si applicable).
2.  **Installer les dépendances** :
    ```bash
    pip install -r requirements.txt
    ```
3.  **Appliquer les migrations** de la base de données :
    ```bash
    python manage.py migrate
    ```
4.  **Créer un superutilisateur** pour accéder à l'interface d'administration :
    ```bash
    python manage.py createsuperuser
    ```
5.  **Lancer le serveur de développement** :
    ```bash
    python manage.py runserver
    ```

L'application sera alors accessible à l'adresse `http://127.0.0.1:8000`.