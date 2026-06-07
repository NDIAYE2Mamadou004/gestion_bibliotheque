"""
Logique métier : CRUD livres, membres, prêts/retours, pénalités, recherche.
"""
from typing import List, Optional, Dict
from datetime import date, datetime, timedelta
from database import get_connection
from models import Livre, Membre, Pret

TAUX_PENALITE_PAR_JOUR = 500  # FCFA par jour de retard

# ─── LIVRES ───

def ajouter_livre(livre: Livre) -> int:
    """Ajoute un livre au catalogue."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO livres (titre, auteur, categorie, isbn, annee_publication, disponible) VALUES (?, ?, ?, ?, ?, ?)",
        (livre.titre, livre.auteur, livre.categorie, livre.isbn, livre.annee_publication, 1 if livre.disponible else 0)
    )
    conn.commit()
    livre_id = cursor.lastrowid
    conn.close()
    return livre_id

def lister_livres() -> List[Dict]:
    """Liste tous les livres."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM livres ORDER BY titre")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def rechercher_livres(mot_cle: str = "", categorie: str = "", disponible_only: bool = False) -> List[Dict]:
    """Recherche avancée de livres."""
    conn = get_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM livres WHERE 1=1"
    params = []
    
    if mot_cle:
        query += " AND (titre LIKE ? OR auteur LIKE ? OR isbn LIKE ?)"
        params.extend([f"%{mot_cle}%", f"%{mot_cle}%", f"%{mot_cle}%"])
    
    if categorie:
        query += " AND categorie = ?"
        params.append(categorie)
    
    if disponible_only:
        query += " AND disponible = 1"

    query += " ORDER BY titre"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def lister_categories() -> List[str]:
    """Retourne la liste des catégories uniques."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT categorie FROM livres ORDER BY categorie")
    rows = cursor.fetchall()
    conn.close()
    return [row["categorie"] for row in rows]

def modifier_livre(livre_id: int, livre: Livre) -> bool:
    """Modifie un livre."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE livres SET titre=?, auteur=?, categorie=?, isbn=?, annee_publication=? WHERE id=?",
        (livre.titre, livre.auteur, livre.categorie, livre.isbn, livre.annee_publication, livre_id)
    )
    conn.commit()
    modified = cursor.rowcount > 0
    conn.close()
    return modified

def supprimer_livre(livre_id: int) -> bool:
    """Supprime un livre."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM livres WHERE id = ?", (livre_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted

# ─── MEMBRES ───

def ajouter_membre(membre: Membre) -> int:
    """Ajoute un membre."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO membres (nom, prenom, email, telephone) VALUES (?, ?, ?, ?)",
        (membre.nom, membre.prenom, membre.email, membre.telephone)
    )
    conn.commit()
    membre_id = cursor.lastrowid
    conn.close()
    return membre_id

def lister_membres() -> List[Dict]:
    """Liste tous les membres."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM membres ORDER BY nom, prenom")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def rechercher_membre_par_id(membre_id: int) -> Optional[Dict]:
    """Recherche un membre par ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM membres WHERE id = ?", (membre_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def supprimer_membre(membre_id: int) -> bool:
    """Supprime un membre."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM membres WHERE id = ?", (membre_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted

# ─── PRÊTS ───

def _str_to_date(s: str) -> date:
    return datetime.strptime(s, "%Y-%m-%d").date()

def _date_to_str(d: date) -> str:
    return d.strftime("%Y-%m-%d")

def emprunter_livre(livre_id: int, membre_id: int, duree_jours: int = 14) -> Optional[int]:
    """Crée un prêt. Retourne l'ID du prêt ou None si le livre n'est pas disponible."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Vérifier disponibilité
    cursor.execute("SELECT disponible FROM livres WHERE id = ?", (livre_id,))
    row = cursor.fetchone()
    if not row or not row["disponible"]:
        conn.close()
        return None

    date_pret = date.today()
    date_retour = date_pret + timedelta(days=duree_jours)

    cursor.execute(
        "INSERT INTO prets (livre_id, membre_id, date_pret, date_retour_prevue) VALUES (?, ?, ?, ?)",
        (livre_id, membre_id, _date_to_str(date_pret), _date_to_str(date_retour))
    )
    pret_id = cursor.lastrowid

    # Marquer le livre comme indisponible
    cursor.execute("UPDATE livres SET disponible = 0 WHERE id = ?", (livre_id,))

    conn.commit()
    conn.close()
    return pret_id

def retourner_livre(pret_id: int) -> Dict:
    """Effectue le retour d'un livre et calcule la pénalité."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM prets WHERE id = ?", (pret_id,))
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        return {"success": False, "error": "Prêt non trouvé"}

    if row["date_retour_effective"]:
        conn.close()
        return {"success": False, "error": "Ce livre a déjà été retourné"}

    date_retour_prevue = _str_to_date(row["date_retour_prevue"])
    date_retour_eff = date.today()

    # Calcul pénalité
    penalite = 0.0
    if date_retour_eff > date_retour_prevue:
        jours_retard = (date_retour_eff - date_retour_prevue).days
        penalite = jours_retard * TAUX_PENALITE_PAR_JOUR

    cursor.execute(
        "UPDATE prets SET date_retour_effective = ?, penalite = ? WHERE id = ?",
        (_date_to_str(date_retour_eff), penalite, pret_id)
    )

    # Rendre le livre disponible
    cursor.execute("UPDATE livres SET disponible = 1 WHERE id = ?", (row["livre_id"],))

    conn.commit()
    conn.close()

    return {
        "success": True,
        "penalite": penalite,
        "jours_retard": max(0, (date_retour_eff - date_retour_prevue).days)
    }

def lister_prets_en_cours() -> List[Dict]:
    """Liste tous les prêts non retournés."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.id, p.date_pret, p.date_retour_prevue,
        l.titre, l.auteur, m.nom, m.prenom, m.telephone
        FROM prets p
        JOIN livres l ON p.livre_id = l.id
        JOIN membres m ON p.membre_id = m.id
        WHERE p.date_retour_effective IS NULL
        ORDER BY p.date_retour_prevue
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def lister_prets_membre(membre_id: int) -> List[Dict]:
    """Liste l'historique des prêts d'un membre."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.id, p.date_pret, p.date_retour_prevue, p.date_retour_effective, p.penalite,
        l.titre, l.auteur
        FROM prets p
        JOIN livres l ON p.livre_id = l.id
        WHERE p.membre_id = ?
        ORDER BY p.date_pret DESC
    """, (membre_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def lister_prets_retard() -> List[Dict]:
    """Liste les prêts en retard."""
    today = _date_to_str(date.today())
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.id, p.date_pret, p.date_retour_prevue,
        l.titre, l.auteur, m.nom, m.prenom, m.telephone
        FROM prets p
        JOIN livres l ON p.livre_id = l.id
        JOIN membres m ON p.membre_id = m.id
        WHERE p.date_retour_effective IS NULL AND p.date_retour_prevue < ?
        ORDER BY p.date_retour_prevue
    """, (today,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# ─── STATISTIQUES ───

def stats_bibliotheque() -> Dict:
    """Retourne quelques statistiques."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as total FROM livres")
    total_livres = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as dispo FROM livres WHERE disponible = 1")
    dispo = cursor.fetchone()["dispo"]

    cursor.execute("SELECT COUNT(*) as total FROM membres")
    total_membres = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as en_cours FROM prets WHERE date_retour_effective IS NULL")
    prets_en_cours = cursor.fetchone()["total"]

    cursor.execute("SELECT SUM(penalite) as total FROM prets")
    total_penalites = cursor.fetchone()["total"] or 0.0

    conn.close()

    return {
        "total_livres": total_livres,
        "disponibles": dispo,
        "empruntes": total_livres - dispo,
        "total_membres": total_membres,
        "prets_en_cours": prets_en_cours,
        "total_penalites": total_penalites
    }