"""
models.py
Classes métier pour la gestion des congés
"""

from datetime import datetime
from typing import Optional
from abc import ABC, abstractmethod


class Employe:
    """Classe représentant un employé de l'entreprise"""
    
    def __init__(self, matricule: str, nom: str, prenom: str, 
                 service: str, solde_conges: int, id_employe: Optional[int] = None):
        self.__id = id_employe
        self.__matricule = matricule
        self.__nom = nom
        self.__prenom = prenom
        self.__service = service
        self.__solde_conges = solde_conges
    
    # Getters (encapsulation)
    @property
    def id(self) -> Optional[int]:
        return self.__id
    
    @property
    def matricule(self) -> str:
        return self.__matricule
    
    @property
    def nom(self) -> str:
        return self.__nom
    
    @property
    def prenom(self) -> str:
        return self.__prenom
    
    @property
    def service(self) -> str:
        return self.__service
    
    @property
    def solde_conges(self) -> int:
        return self.__solde_conges
    
    # Setter avec validation
    @solde_conges.setter
    def solde_conges(self, nouveau_solde: int):
        if nouveau_solde < 0:
            raise ValueError("Le solde de congés ne peut pas être négatif")
        self.__solde_conges = nouveau_solde
    
    def deduire_jours(self, nb_jours: int) -> bool:
        """Déduit des jours du solde si possible"""
        if nb_jours > self.__solde_conges:
            return False
        self.__solde_conges -= nb_jours
        return True
    
    def __str__(self) -> str:
        return f"{self.__prenom} {self.__nom} ({self.__matricule}) - {self.__service} - Solde: {self.__solde_conges} jours"


class DemandeConge(ABC):
    """Classe abstraite de base pour toutes les demandes de congé"""
    
    STATUT_EN_ATTENTE = "En attente"
    STATUT_ACCEPTE = "Accepté"
    STATUT_REFUSE = "Refusé"
    
    def __init__(self, employe_id: int, date_debut: str, date_fin: str,
                 statut: str = STATUT_EN_ATTENTE, commentaire: str = "",
                 id_demande: Optional[int] = None):
        self.__id = id_demande
        self.__employe_id = employe_id
        self.__date_debut = date_debut
        self.__date_fin = date_fin
        self.__statut = statut
        self.__commentaire = commentaire
        
        # Validation des dates
        if not self._valider_dates():
            raise ValueError("La date de fin doit être postérieure à la date de début")
    
    def _valider_dates(self) -> bool:
        """Valide que date_fin >= date_debut"""
        try:
            debut = datetime.strptime(self.__date_debut, "%Y-%m-%d")
            fin = datetime.strptime(self.__date_fin, "%Y-%m-%d")
            return fin >= debut
        except ValueError:
            return False
    
    def calculer_nb_jours(self) -> int:
        """Calcule le nombre de jours de la demande (incluant les deux dates)"""
        debut = datetime.strptime(self.__date_debut, "%Y-%m-%d")
        fin = datetime.strptime(self.__date_fin, "%Y-%m-%d")
        return (fin - debut).days + 1
    
    @abstractmethod
    def get_type_conge(self) -> str:
        """Retourne le type de congé (polymorphisme)"""
        pass
    
    @abstractmethod
    def calculer_jours_deduits(self) -> int:
        """Calcule le nombre de jours à déduire du solde (peut varier selon le type)"""
        pass
    
    # Getters
    @property
    def id(self) -> Optional[int]:
        return self.__id
    
    @property
    def employe_id(self) -> int:
        return self.__employe_id
    
    @property
    def date_debut(self) -> str:
        return self.__date_debut
    
    @property
    def date_fin(self) -> str:
        return self.__date_fin
    
    @property
    def statut(self) -> str:
        return self.__statut
    
    @statut.setter
    def statut(self, nouveau_statut: str):
        if nouveau_statut not in [self.STATUT_EN_ATTENTE, self.STATUT_ACCEPTE, self.STATUT_REFUSE]:
            raise ValueError("Statut invalide")
        self.__statut = nouveau_statut
    
    @property
    def commentaire(self) -> str:
        return self.__commentaire
    
    @commentaire.setter
    def commentaire(self, texte: str):
        self.__commentaire = texte
    
    def __str__(self) -> str:
        return (f"Demande {self.get_type_conge()} du {self.__date_debut} au {self.__date_fin} "
                f"({self.calculer_nb_jours()} jours) - Statut: {self.__statut}")


class CongeAnnuel(DemandeConge):
    """Congé annuel standard"""
    
    def get_type_conge(self) -> str:
        return "Annuel"
    
    def calculer_jours_deduits(self) -> int:
        """Les congés annuels déduisent tous les jours"""
        return self.calculer_nb_jours()


class CongeExceptionnel(DemandeConge):
    """Congé exceptionnel (mariage, décès, etc.)"""
    
    def get_type_conge(self) -> str:
        return "Exceptionnel"
    
    def calculer_jours_deduits(self) -> int:
        """Les congés exceptionnels ne déduisent pas du solde (politique entreprise)"""
        return 0


class CongeMaladie(DemandeConge):
    """Congé maladie avec justificatif médical"""
    
    def get_type_conge(self) -> str:
        return "Maladie"
    
    def calculer_jours_deduits(self) -> int:
        """Les congés maladie peuvent avoir des règles spéciales
        Ici: les 3 premiers jours ne sont pas déduits, ensuite oui"""
        nb_jours = self.calculer_nb_jours()
        if nb_jours <= 3:
            return 0
        return nb_jours - 3