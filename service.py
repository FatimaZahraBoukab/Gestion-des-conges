"""
service.py
Couche service contenant la logique métier
"""

from typing import Tuple
from models import Employe, DemandeConge, CongeAnnuel, CongeExceptionnel, CongeMaladie
from database import DatabaseManager
from dao import EmployeDAO, DemandeCongeDAO


class GestionConges:
    """Classe principale orchestrant la gestion des congés"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.employe_dao = EmployeDAO(db_manager)
        self.demande_dao = DemandeCongeDAO(db_manager)
    
    def creer_employe(self, matricule: str, nom: str, prenom: str, 
                      service: str, solde_initial: int = 22) -> Employe:
        """Crée et enregistre un nouvel employé"""
        employe = Employe(matricule, nom, prenom, service, solde_initial)
        employe_id = self.employe_dao.ajouter(employe)
        return self.employe_dao.trouver_par_id(employe_id)
    
    def creer_demande_conge(self, matricule: str, date_debut: str, date_fin: str,
                           type_conge: str, commentaire: str = "") -> Tuple[bool, str]:
        """
        Crée une nouvelle demande de congé
        Retourne (succès, message)
        """
        # Vérifier que l'employé existe
        employe = self.employe_dao.trouver_par_matricule(matricule)
        if not employe:
            return False, f"Employé {matricule} introuvable"
        
        # Créer la demande selon le type
        try:
            if type_conge == "Annuel":
                demande = CongeAnnuel(employe.id, date_debut, date_fin, 
                                     commentaire=commentaire)
            elif type_conge == "Exceptionnel":
                demande = CongeExceptionnel(employe.id, date_debut, date_fin,
                                           commentaire=commentaire)
            elif type_conge == "Maladie":
                demande = CongeMaladie(employe.id, date_debut, date_fin,
                                      commentaire=commentaire)
            else:
                return False, f"Type de congé invalide: {type_conge}"
            
            # Vérifier le solde pour les congés déductibles
            jours_deduits = demande.calculer_jours_deduits()
            if jours_deduits > employe.solde_conges:
                return False, (f"Solde insuffisant: {jours_deduits} jours demandés, "
                             f"{employe.solde_conges} disponibles")
            
            # Enregistrer la demande
            demande_id = self.demande_dao.ajouter(demande)
            return True, f"Demande #{demande_id} créée avec succès (En attente de validation)"
            
        except ValueError as e:
            return False, str(e)
    
    def traiter_demande(self, demande_id: int, accepter: bool, 
                       commentaire_rh: str = "") -> Tuple[bool, str]:
        """
        Traite une demande en attente (acceptation ou refus)
        Retourne (succès, message)
        """
        # Récupérer la demande
        demande = self.demande_dao.trouver_par_id(demande_id)
        if not demande:
            return False, f"Demande #{demande_id} introuvable"
        
        if demande.statut != DemandeConge.STATUT_EN_ATTENTE:
            return False, f"Cette demande a déjà été traitée (statut: {demande.statut})"
        
        # Récupérer l'employé
        employe = self.employe_dao.trouver_par_id(demande.employe_id)
        
        if accepter:
            # Vérifier le solde
            jours_deduits = demande.calculer_jours_deduits()
            if jours_deduits > employe.solde_conges:
                return False, (f"Impossible d'accepter: solde insuffisant "
                             f"({jours_deduits} jours nécessaires, {employe.solde_conges} disponibles)")
            
            # Déduire les jours et mettre à jour
            nouveau_solde = employe.solde_conges - jours_deduits
            self.employe_dao.mettre_a_jour_solde(employe.id, nouveau_solde)
            self.demande_dao.mettre_a_jour_statut(demande_id, DemandeConge.STATUT_ACCEPTE, 
                                                  commentaire_rh)
            
            return True, (f"Demande acceptée. {jours_deduits} jours déduits. "
                         f"Nouveau solde: {nouveau_solde} jours")
        else:
            # Refuser la demande
            self.demande_dao.mettre_a_jour_statut(demande_id, DemandeConge.STATUT_REFUSE,
                                                  commentaire_rh)
            return True, "Demande refusée"
    
    def afficher_demandes_en_attente(self):
        """Affiche toutes les demandes en attente"""
        demandes = self.demande_dao.lister_par_statut(DemandeConge.STATUT_EN_ATTENTE)
        
        if not demandes:
            print("\nAucune demande en attente.")
            return
        
        print("\n" + "="*80)
        print("DEMANDES EN ATTENTE DE VALIDATION")
        print("="*80)
        
        for demande, employe in demandes:
            print(f"\n[Demande #{demande.id}]")
            print(f"  Employé: {employe.prenom} {employe.nom} ({employe.matricule})")
            print(f"  Service: {employe.service}")
            print(f"  Type: {demande.get_type_conge()}")
            print(f"  Période: du {demande.date_debut} au {demande.date_fin}")
            print(f"  Durée: {demande.calculer_nb_jours()} jours")
            print(f"  Jours à déduire: {demande.calculer_jours_deduits()} jours")
            print(f"  Solde actuel: {employe.solde_conges} jours")
            if demande.commentaire:
                print(f"  Commentaire: {demande.commentaire}")
    
    def afficher_historique_employe(self, matricule: str):
        """Affiche l'historique des demandes d'un employé"""
        employe = self.employe_dao.trouver_par_matricule(matricule)
        if not employe:
            print(f"\nEmployé {matricule} introuvable.")
            return
        
        demandes = self.demande_dao.lister_par_employe(employe.id)
        
        print(f"\n{'='*80}")
        print(f"HISTORIQUE DES CONGÉS - {employe.prenom} {employe.nom}")
        print(f"Matricule: {employe.matricule} | Service: {employe.service}")
        print(f"Solde actuel: {employe.solde_conges} jours")
        print(f"{'='*80}")
        
        if not demandes:
            print("Aucune demande enregistrée.")
            return
        
        for demande in demandes:
            print(f"\n[{demande.statut}] {demande.get_type_conge()} - "
                  f"du {demande.date_debut} au {demande.date_fin} ({demande.calculer_nb_jours()} jours)")
            if demande.commentaire:
                print(f"  → {demande.commentaire}")