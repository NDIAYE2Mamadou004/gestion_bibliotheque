"""
Gestion de la base de données SQLite pour la bibliothèque.
"""
import sqlite3
from datetime import date

DB_NAME = "bibliotheque.db"

def get_connection() -> sqlite3.Connection:
    """Retourne une connexion à la base de données."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    # Activer les clés étrangères
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_database() -> None:
    """Crée les tables si elles n'existent pas."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Table livres
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS livres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titre TEXT NOT NULL,
            auteur TEXT NOT NULL,
            categorie TEXT NOT NULL,
            isbn TEXT NOT NULL UNIQUE,
            annee_publication INTEGER NOT NULL,
            disponible INTEGER NOT NULL DEFAULT 1
        )
    """)

    # Table membres
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS membres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            telephone TEXT NOT NULL
        )
    """)

    # Table prêts
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            livre_id INTEGER NOT NULL,
            membre_id INTEGER NOT NULL,
            date_pret TEXT NOT NULL,
            date_retour_prevue TEXT NOT NULL,
            date_retour_effective TEXT,
            penalite REAL DEFAULT 0.0,
            FOREIGN KEY (livre_id) REFERENCES livres(id) ON DELETE CASCADE,
            FOREIGN KEY (membre_id) REFERENCES membres(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()
    print("✅ Base de données bibliothèque initialisée.")