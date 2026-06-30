# Rapport DevOps - Bibliotheque DevOps

## Page de garde

Etablissement : Ibn Tofail 
Module : DevOps  
Projet : Bibliotheque DevOps - API de gestion de bibliotheque  
Etudiants : Wissal Meghzaze
Annee universitaire : 2025-2026  
Enseignant : Pr. Soufiane HAMIDA

## Introduction

Ce projet repond au sujet 02 de l'examen DevOps : une API REST de gestion de bibliotheque. L'application permet de consulter un catalogue de livres, rechercher par titre, auteur ou categorie, creer des auteurs et des livres, enregistrer des emprunts, suivre les emprunts actifs et conserver l'historique des retours.

L'objectif principal n'est pas seulement de livrer une application fonctionnelle, mais de l'integrer dans une chaine DevOps complete : gestion Git professionnelle, tests automatises, conteneurisation Docker, pipeline CI/CD et documentation claire.

## Architecture de l'application

L'application est monolithique et legere. Elle est developpee en Python 3.12 avec la bibliotheque standard afin de reduire les dependances externes et de faciliter l'execution dans un pipeline CI.

Composants :

- `app/server.py` expose l'API REST et sert l'interface web.
- `app/library.py` contient la logique metier et les acces SQLite.
- `app/static/` contient l'interface HTML, CSS et JavaScript.
- `data/library.db` contient la base SQLite locale, creee automatiquement au demarrage.
- `tests/` contient les tests automatises.

Choix techniques :

- Python standard library : simple, portable, rapide a tester.
- SQLite : base relationnelle suffisante pour un mini-projet, persistante et facile a embarquer.
- Docker Compose : execution reproductible en une commande.
- GitHub Actions : integration native avec GitHub et publication simple vers GHCR.

## Modele de donnees

La base contient trois tables :

- `authors` : auteurs avec nom et biographie.
- `books` : livres avec titre, categorie, ISBN, nombre d'exemplaires et auteur.
- `loans` : transactions d'emprunt avec livre, emprunteur, date d'emprunt et date de retour.

Les contraintes SQL garantissent l'unicite de l'ISBN, l'unicite du nom d'auteur, l'existence de l'auteur pour chaque livre et l'existence du livre pour chaque emprunt.

## Fonctionnalites principales

L'API expose les routes suivantes :

- `GET /api/health` pour verifier l'etat du service.
- `GET /api/books?q=...` pour lister et rechercher les livres.
- `POST /api/books` pour ajouter un livre.
- `GET /api/authors` et `POST /api/authors` pour gerer les auteurs.
- `GET /api/loans?active=true` pour consulter les emprunts.
- `POST /api/loans` pour creer un emprunt.
- `POST /api/loans/{id}/return` pour rendre un livre.

L'interface web permet de rechercher dans le catalogue, creer un emprunt, filtrer les emprunts actifs et enregistrer un retour.

## Strategie Git

Le workflow recommande utilise trois types de branches :

- `main` pour la version stable et publiable.
- `develop` pour l'integration.
- `feature/*` pour chaque fonctionnalite.

Chaque fonctionnalite doit etre integree par pull request avec relecture par l'autre membre du binome. Les messages de commit suivent le style Conventional Commits : `feat:`, `fix:`, `test:`, `docs:`, `ci:`.

## Conteneurisation

Le `Dockerfile` utilise `python:3.12-slim`, copie uniquement le code applicatif, cree un utilisateur non-root et expose le port 8000. Le fichier `docker-compose.yml` decrit le service applicatif, le volume persistant SQLite et un healthcheck HTTP.

Commande :

```bash
docker compose up --build
```

## Pipeline CI/CD

Le pipeline GitHub Actions est defini dans `.github/workflows/ci.yml`. Il se declenche sur push et pull request vers `main` et `develop`.

Etapes :

1. Recuperation du depot.
2. Installation de Python 3.12.
3. Verification syntaxique avec `scripts/lint.py`.
4. Execution des tests `unittest`.
5. Construction de l'image Docker.
6. Publication vers GitHub Container Registry lorsque la branche est `main`.

Le badge du pipeline est ajoute dans le README.

## Kubernetes

Le dossier `k8s/` contient :

- `configmap.yaml` pour la configuration.
- `deployment.yaml` pour deployer l'application.
- `service.yaml` pour exposer le service.

Test Minikube recommande :

```bash
kubectl apply -f k8s/
kubectl get pods
kubectl port-forward service/bibliotheque-service 8000:8000
```

## Tests

Les tests couvrent :

- La recherche dans le catalogue initialise.
- Le cycle emprunt puis retour.
- Le rejet d'un auteur duplique.

Commande :

```bash
python -m unittest discover -s tests -v
```

## Difficultes rencontrees et solutions

Le principal risque etait de produire un projet trop dependant d'outils externes. La solution adoptee consiste a utiliser Python standard library et SQLite. Cela simplifie le pipeline, reduit le temps d'installation et rend l'application facile a comprendre par les etudiants.

## Repartition du travail

Wissal Meghzaze : backend, modele de donnees, API REST, tests, interface web, Docker, CI/CD, documentation et rapport.  

Cette repartition est indicative et doit etre adaptee selon les commits reels du binome.

## Conclusion

Bibliotheque DevOps fournit une application fonctionnelle et une chaine DevOps complete. Le projet couvre les objectifs du module : versionnement Git, tests automatises, conteneurisation, pipeline CI/CD, documentation et deploiement optionnel Kubernetes.

Perspectives :

- Ajouter une authentification administrateur.
- Ajouter la modification et la suppression des livres.
- Ajouter une base PostgreSQL pour un deploiement de production.
- Ajouter des captures d'ecran du pipeline, de Docker Compose et de Kubernetes dans la version finale du rapport PDF.
