# Bibliotheque DevOps

[![CI/CD](https://github.com/OWNER/bibliotheque-devops/actions/workflows/ci.yml/badge.svg)](https://github.com/OWNER/bibliotheque-devops/actions/workflows/ci.yml)

Mini-projet DevOps 2025-2026 - Sujet 02 : API de gestion de bibliotheque.

## Fonctionnalites

- Catalogue de livres avec auteurs, categorie, ISBN et nombre d'exemplaires.
- Recherche par titre, auteur ou categorie.
- Creation d'auteurs et de livres via API REST.
- Gestion des emprunts en cours et historique des transactions.
- Retour d'un emprunt avec mise a jour automatique du stock disponible.
- Interface web simple servie par l'application.
- Persistance SQLite.

## Stack technique

- Python 3.12 standard library (`http.server`, `sqlite3`, `unittest`).
- SQLite pour la persistance.
- Docker et Docker Compose pour l'execution reproductible.
- GitHub Actions pour CI/CD.
- GitHub Container Registry pour la publication d'image.
- Kubernetes optionnel dans `k8s/`.

## Lancement local

```bash
python -m app.server
```

Application : `http://localhost:8000`

## Lancement Docker

```bash
docker compose up --build
```

## Tests et lint

```bash
python scripts/lint.py
python -m unittest discover -s tests -v
```

## API REST

| Methode | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/health` | Etat du service |
| GET | `/api/books?q=devops` | Liste et recherche des livres |
| POST | `/api/books` | Creation d'un livre |
| GET | `/api/authors` | Liste des auteurs |
| POST | `/api/authors` | Creation d'un auteur |
| GET | `/api/loans?active=true` | Liste des emprunts |
| POST | `/api/loans` | Creation d'un emprunt |
| POST | `/api/loans/{id}/return` | Retour d'un livre |

Exemple :

```bash
curl -X POST http://localhost:8000/api/loans \
  -H "Content-Type: application/json" \
  -d "{\"book_id\":1,\"borrower\":\"Amina Test\"}"
```

## Workflow Git recommande

- `main` : branche de production.
- `develop` : integration continue des fonctionnalites.
- `feature/*` : developpement par fonctionnalite.
- Pull request obligatoire de `feature/*` vers `develop`, puis de `develop` vers `main`.
- Messages de commit au format Conventional Commits, par exemple `feat: add loan return endpoint`.

## CI/CD

Le pipeline `.github/workflows/ci.yml` s'execute sur push et pull request vers `main` et `develop`.

Etapes :

1. Checkout du code.
2. Installation de Python.
3. Lint par compilation Python.
4. Tests unitaires.
5. Build de l'image Docker.
6. Publication automatique vers GHCR uniquement sur `main`.

Avant depot, remplacer `OWNER` dans les fichiers par le nom du compte GitHub ou de l'organisation.

## Kubernetes bonus

```bash
kubectl apply -f k8s/
kubectl get pods
kubectl port-forward service/bibliotheque-service 8000:8000
```

## Structure

```text
app/
  library.py        Logique metier et acces SQLite
  server.py         Serveur HTTP + API REST
  static/           Interface web
tests/              Tests unitaires
scripts/lint.py     Verification syntaxique
k8s/                Manifestes Kubernetes
docs/               Rapport et documents de rendu
```

