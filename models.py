"""
Modèles de données pour la gestion de bibliothèque.
"""
from dataclasses import dataclass
from typing import Optional
from datetime import date


@dataclass
class Livre:
    """Représente un livre du catalogue."""
    id: Optional[int]
    titre: str
    auteur: str
    categorie: str
    isbn: str
    annee_publication: int
    disponible: bool = True

    def __post_init__(self):
        if not self.titre or not self.auteur:
            raise ValueError("Le titre et l'auteur sont obligatoires")
        if self.annee_publication < 1000 or self.annee_publication > 2100:
            raise ValueError("Année de publication invalide")


@dataclass
class Membre:
    """Représente un membre de la bibliothèque."""
    id: Optional[int]
    nom: str
    prenom: str
    email: str
    telephone: str

    def __post_init__(self):
        if "@" not in self.email:
            raise ValueError("Email invalide")
        if not self.telephone:
            raise ValueError("Le téléphone est obligatoire")


@dataclass
class Pret:
    """Représente un prêt de livre."""
    id: Optional[int]
    livre_id: int
    membre_id: int
    date_pret: date
    date_retour_prevue: date
    date_retour_effective: Optional[date] = None
    penalite: float = 0.0

    def __post_init__(self):
        if self.date_pret > self.date_retour_prevue:
            raise ValueError("La date de prêt doit être avant la date de retour prévue")
