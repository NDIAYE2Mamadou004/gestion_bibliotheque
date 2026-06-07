"""
Interface CLI interactive pour la gestion de bibliothèque.
Lancez : python main.py
"""
import os
import sys
from datetime import date, timedelta
from database import init_database
from models import Livre, Membre, Pret
from services import (
    ajouter_livre, lister_livres, rechercher_livres, lister_categories,
    modifier_livre, supprimer_livre,
    ajouter_membre, lister_membres, rechercher_membre_par_id, supprimer_membre,
    emprunter_livre, retourner_livre, lister_prets_en_cours,
    lister_prets_membre, lister_prets_retard, stats_bibliotheque
)

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def pause():
    input("\nAppuyez sur Entrée pour continuer...")

def menu_principal():
    return """
╔══════════════════════════════════════════╗
║     GESTION DE BIBLIOTHÈQUE - Python   ║
╠══════════════════════════════════════════╣
║  1. Ajouter un livre                   ║
║  2. Lister / Rechercher des livres     ║
║  3. Modifier un livre                  ║
║  4. Supprimer un livre                 ║
║  5. Gérer les membres                  ║
║  6. Emprunter un livre                 ║
║  7. Retourner un livre                 ║
║  8. Prêts en cours & retards           ║
║  9. Historique d'un membre             ║
║ 10. Statistiques                       ║
║  0. Quitter                            ║
╚══════════════════════════════════════════╝
Votre choix : """

def afficher_livre(l: dict):
    statut = "✅ Dispo" if l["disponible"] else "❌ Emprunté"
    print(f"  ID {l['id']:3} | {l['titre'][:30]:30} | {l['auteur'][:20]:20} | {l['categorie'][:12]:12} | {statut}")

def afficher_membre(m: dict):
    print(f"  ID {m['id']:3} | {m['prenom']} {m['nom']} | {m['email']} | {m['telephone']}")

def main():
    init_database()
    
    while True:
        clear()
        choix = input(menu_principal()).strip()

        # ── 1. Ajouter livre ──
        if choix == "1":
            print("\n--- Nouveau livre ---")
            try:
                titre = input("Titre : ").strip()
                auteur = input("Auteur : ").strip()
                categorie = input("Catégorie : ").strip().capitalize()
                isbn = input("ISBN : ").strip()
                annee = int(input("Année de publication : "))
                lid = ajouter_livre(Livre(None, titre, auteur, categorie, isbn, annee))
                print(f"✅ Livre ajouté avec l'ID {lid}")
            except Exception as e:
                print(f"❌ Erreur : {e}")
            pause()

        # ── 2. Lister / Rechercher ──
        elif choix == "2":
            print("\n1. Tous les livres")
            print("2. Recherche avancée")
            sub = input(">>> ").strip()
            
            if sub == "1":
                livres = lister_livres()
            elif sub == "2":
                mot = input("Mot-clé (titre/auteur/ISBN) : ").strip()
                cats = lister_categories()
                if cats:
                    print(f"\nCatégories disponibles : {', '.join(cats)}")
                cat = input("Catégorie (laisser vide pour toutes) : ").strip().capitalize()
                disp = input("Uniquement disponibles ? (o/n) : ").strip().lower() == "o"
                livres = rechercher_livres(mot, cat, disp)
            else:
                livres = []
            
            if not livres:
                print("\n📭 Aucun livre trouvé.")
            else:
                print(f"\n📚 {len(livres)} livre(s) :\n")
                for l in livres:
                    afficher_livre(l)
            pause()

        # ── 3. Modifier livre ──
        elif choix == "3":
            try:
                lid = int(input("ID du livre à modifier : "))
                livres = lister_livres()
                livre = next((l for l in livres if l["id"] == lid), None)
                if not livre:
                    print("❌ Livre non trouvé.")
                    pause()
                    continue
                print(f"\nLivre actuel : {livre['titre']} par {livre['auteur']}")
                print("(Laissez vide pour garder la valeur)")
                titre = input(f"Titre [{livre['titre']}] : ").strip() or livre['titre']
                auteur = input(f"Auteur [{livre['auteur']}] : ").strip() or livre['auteur']
                categorie = input(f"Catégorie [{livre['categorie']}] : ").strip().capitalize() or livre['categorie']
                isbn = input(f"ISBN [{livre['isbn']}] : ").strip() or livre['isbn']
                annee_str = input(f"Année [{livre['annee_publication']}] : ").strip()
                annee = int(annee_str) if annee_str else livre['annee_publication']
                
                updated = Livre(None, titre, auteur, categorie, isbn, annee)
                if modifier_livre(lid, updated):
                    print("✅ Livre modifié.")
                else:
                    print("❌ Erreur.")
            except Exception as e:
                print(f"❌ Erreur : {e}")
            pause()

        # ── 4. Supprimer livre ──
        elif choix == "4":
            try:
                lid = int(input("ID du livre à supprimer : "))
                livres = lister_livres()
                livre = next((l for l in livres if l["id"] == lid), None)
                if not livre:
                    print("❌ Livre non trouvé.")
                    pause()
                    continue
                confirm = input(f"Supprimer '{livre['titre']}' ? (o/n) : ").lower()
                if confirm == "o":
                    if supprimer_livre(lid):
                        print("✅ Livre supprimé.")
                    else:
                        print("❌ Erreur.")
                else:
                    print("Annulé.")
            except Exception as e:
                print(f"❌ Erreur : {e}")
            pause()

        # ── 5. Membres ──
        elif choix == "5":
            print("\n1. Ajouter un membre")
            print("2. Lister les membres")
            print("3. Supprimer un membre")
            sub = input(">>> ").strip()
            
            if sub == "1":
                try:
                    print("\n--- Nouveau membre ---")
                    nom = input("Nom : ").strip().upper()
                    prenom = input("Prénom : ").strip().capitalize()
                    email = input("Email : ").strip().lower()
                    tel = input("Téléphone : ").strip()
                    mid = ajouter_membre(Membre(None, nom, prenom, email, tel))
                    print(f"✅ Membre ajouté (ID {mid})")
                except Exception as e:
                    print(f"❌ Erreur : {e}")
            elif sub == "2":
                membres = lister_membres()
                if membres:
                    print(f"\n👤 {len(membres)} membre(s) :\n")
                    for m in membres:
                        afficher_membre(m)
                else:
                    print("📭 Aucun membre.")
            elif sub == "3":
                try:
                    mid = int(input("ID membre à supprimer : "))
                    if supprimer_membre(mid):
                        print("✅ Membre supprimé.")
                    else:
                        print("❌ Membre non trouvé.")
                except Exception as e:
                    print(f"❌ Erreur : {e}")
            pause()

        # ── 6. Emprunter ──
        elif choix == "6":
            try:
                print("\n--- Emprunt ---")
                livres = lister_livres()
                dispos = [l for l in livres if l["disponible"]]
                if not dispos:
                    print("❌ Aucun livre disponible actuellement.")
                    pause()
                    continue
                print(f"\n📚 Livres disponibles ({len(dispos)}) :")
                for l in dispos:
                    afficher_livre(l)
                
                lid = int(input("\nID du livre : "))
                mid = int(input("ID du membre : "))
                duree = input("Durée du prêt en jours (défaut 14) : ").strip()
                duree = int(duree) if duree else 14
                
                pret_id = emprunter_livre(lid, mid, duree)
                if pret_id:
                    date_retour = date.today() + timedelta(days=duree)
                    print(f"✅ Prêt enregistré (ID {pret_id})")
                    print(f"   📅 Retour prévu le : {date_retour.strftime('%d/%m/%Y')}")
                else:
                    print("❌ Livre non disponible ou introuvable.")
            except Exception as e:
                print(f"❌ Erreur : {e}")
            pause()

        # ── 7. Retourner ──
        elif choix == "7":
            try:
                prets = lister_prets_en_cours()
                if not prets:
                    print("\n📭 Aucun prêt en cours.")
                    pause()
                    continue
                print(f"\n📋 Prêts en cours ({len(prets)}) :")
                for p in prets:
                    print(f"  ID Prêt {p['id']} | '{p['titre'][:25]}' | {p['prenom']} {p['nom']} | Retour : {p['date_retour_prevue']}")
                
                pid = int(input("\nID du prêt à retourner : "))
                result = retourner_livre(pid)
                if result["success"]:
                    print("✅ Livre retourné avec succès.")
                    if result["penalite"] > 0:
                        print(f"   ⚠️  Retard de {result['jours_retard']} jour(s)")
                        print(f"   💰 Pénalité : {result['penalite']:,} FCFA")
                    else:
                        print("   ✅ Retour dans les délais")
                else:
                    print(f"❌ {result['error']}")
            except Exception as e:
                print(f"❌ Erreur : {e}")
            pause()

        # ── 8. Prêts en cours & retards ──
        elif choix == "8":
            print("\n1. Prêts en cours")
            print("2. Prêts en retard")
            sub = input(">>> ").strip()
            
            if sub == "1":
                prets = lister_prets_en_cours()
                if not prets:
                    print("\n📭 Aucun prêt en cours.")
                else:
                    print(f"\n📋 {len(prets)} prêt(s) en cours :\n")
                    for p in prets:
                        print(f"  Prêt #{p['id']} | '{p['titre'][:25]}' | {p['prenom']} {p['nom']} | 📞 {p['telephone']} | Retour : {p['date_retour_prevue']}")
            elif sub == "2":
                prets = lister_prets_retard()
                if not prets:
                    print("\n✅ Aucun retard.")
                else:
                    print(f"\n⚠️  {len(prets)} prêt(s) en retard :\n")
                    for p in prets:
                        print(f"  Prêt #{p['id']} | '{p['titre'][:25]}' | {p['prenom']} {p['nom']} | 📞 {p['telephone']} | Retour prévu : {p['date_retour_prevue']}")
            pause()

        # ── 9. Historique membre ──
        elif choix == "9":
            try:
                mid = int(input("ID du membre : "))
                membre = rechercher_membre_par_id(mid)
                if not membre:
                    print("❌ Membre non trouvé.")
                    pause()
                    continue
                prets = lister_prets_membre(mid)
                print(f"\n📖 Historique de {membre['prenom']} {membre['nom']} :\n")
                if not prets:
                    print("  Aucun emprunt.")
                else:
                    for p in prets:
                        statut = "✅ Retourné" if p["date_retour_effective"] else "⏳ En cours"
                        penalite_str = f" | 💰 {p['penalite']:,} FCFA" if p["penalite"] else ""
                        print(f"  '{p['titre'][:25]}' | {p['date_pret']} → {p['date_retour_prevue']} | {statut}{penalite_str}")
            except Exception as e:
                print(f"❌ Erreur : {e}")
            pause()

        # ── 10. Statistiques ──
        elif choix == "10":
            stats = stats_bibliotheque()
            print(f"\n{'='*35}")
            print(f"  📊 STATISTIQUES BIBLIOTHÈQUE")
            print(f"{'='*35}")
            print(f"  📚 Total livres      : {stats['total_livres']}")
            print(f"  ✅ Disponibles       : {stats['disponibles']}")
            print(f"  ❌ Empruntés         : {stats['empruntes']}")
            print(f"  👤 Total membres     : {stats['total_membres']}")
            print(f"  📋 Prêts en cours   : {stats['prets_en_cours']}")
            print(f"  💰 Pénalités totales : {stats['total_penalites']:,} FCFA")
            print(f"{'='*35}")
            pause()

        # ── 0. Quitter ──
        elif choix == "0":
            print("\n👋 Au revoir !")
            sys.exit(0)
        else:
            print("❌ Choix invalide.")
            pause()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Interrompu. Au revoir !")