# 📖 Gestion de Bibliothèque — Python + SQLite

Application CLI simple et modulaire pour gérer une bibliothèque : catalogue de livres, membres, prêts/retours avec calcul automatique des pénalités de retard.

---

## 🗂️ Architecture (séparation des niveaux)

| Fichier | Rôle |
|---------|------|
| `models.py` | Classes de données (`Livre`, `Membre`, `Pret`) + validation |
| `database.py` | Connexion SQLite, création des tables, clés étrangères |
| `services.py` | **Logique métier** : CRUD, prêts, retours, pénalités, recherche, stats |
| `main.py` | **Interface CLI** : menus interactifs, affichage |

> Aucun framework externe requis — 100 % Python standard.

---

## 🚀 Lancement

```bash
cd gestion_bibliotheque
python main.py
```

---

## ⚡ Fonctionnalités

- **Livres** : Ajout, liste, recherche (titre/auteur/ISBN/catégorie), modification, suppression
- **Membres** : Ajout, liste, suppression
- **Prêts** : Emprunt avec durée personnalisée, retour automatique
- **Pénalités** : Calcul automatique si retard (500 FCFA/jour)
- **Recherche** : Par mot-clé, catégorie, disponibilité
- **Suivi** : Prêts en cours, retards, historique par membre
- **Statistiques** : Tableau de bord de la bibliothèque

---

## 🗃️ Schéma de la base SQLite

```
livres(id, titre, auteur, categorie, isbn, annee_publication, disponible)
membres(id, nom, prenom, email, telephone)
prets(id, livre_id, membre_id, date_pret, date_retour_prevue, date_retour_effective, penalite)
```

---

## 📌 Exemple d'utilisation rapide

1. Lancer `python main.py`
2. Choisir **1** → Ajouter un livre (ex: "Les Misérables", Victor Hugo, Roman, ISBN-123, 1862)
3. Choisir **5** → Ajouter un membre (ex: DUPONT, Jean, jean@mail.com, 77 123 45 67)
4. Choisir **6** → Emprunter le livre (ID livre, ID membre, durée 14 jours)
5. Choisir **8** → Voir les prêts en cours
6. Choisir **7** → Retourner le livre (calcul auto des pénalités si retard)

---

## 🔮 Extensions possibles

- Export PDF des prêts / fiches membre
- Interface graphique Tkinter
- Alertes email/SMS pour les retards
- Scan ISBN automatique

---

**Auteur** : Mamadou Ndiaye — L2 IAGE
