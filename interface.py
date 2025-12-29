"""
interface.py
Interface utilisateur en mode console
"""

from database import DatabaseManager
from service import GestionConges


class InterfaceConsole:
    """Interface utilisateur en mode console"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.gestion = None
    
    def demarrer(self):
        """Démarre l'application"""
        print("\n" + "="*80)
        print(" "*25 + "SYSTÈME DE GESTION DES CONGÉS")
        print("="*80 + "\n")
        
        with self.db_manager as db:
            db.initialiser_base()
            self.gestion = GestionConges(db)
            self.menu_principal()
    
    def menu_principal(self):
        """Affiche le menu principal"""
        while True:
            print("\n" + "-"*80)
            print("MENU PRINCIPAL")
            print("-"*80)
            print("1. Gestion des employés")
            print("2. Créer une demande de congé")
            print("3. Traiter les demandes en attente (RH)")
            print("4. Consulter l'historique d'un employé")
            print("5. Lister tous les employés")
            print("0. Quitter")
            print("-"*80)
            
            choix = input("\nVotre choix: ").strip()
            
            if choix == "1":
                self.menu_employes()
            elif choix == "2":
                self.creer_demande_interactive()
            elif choix == "3":
                self.traiter_demandes_interactive()
            elif choix == "4":
                self.consulter_historique_interactive()
            elif choix == "5":
                self.lister_employes()
            elif choix == "0":
                print("\nAu revoir!")
                break
            else:
                print("❌ Choix invalide")
    
    def menu_employes(self):
        """Menu de gestion des employés"""
        print("\n--- Ajouter un employé ---")
        
        matricule = input("Matricule: ").strip()
        nom = input("Nom: ").strip()
        prenom = input("Prénom: ").strip()
        service = input("Service: ").strip()
        
        try:
            solde = int(input("Solde initial de congés (défaut=22): ").strip() or "22")
            employe = self.gestion.creer_employe(matricule, nom, prenom, service, solde)
            print(f"\n✓ Employé créé: {employe}")
        except ValueError as e:
            print(f"\n❌ Erreur: {e}")
    
    def creer_demande_interactive(self):
        """Création interactive d'une demande de congé"""
        print("\n--- Créer une demande de congé ---")
        
        matricule = input("Matricule de l'employé: ").strip()
        date_debut = input("Date de début (YYYY-MM-DD): ").strip()
        date_fin = input("Date de fin (YYYY-MM-DD): ").strip()
        
        print("\nTypes de congé disponibles:")
        print("  1. Annuel")
        print("  2. Exceptionnel")
        print("  3. Maladie")
        type_choix = input("Choix: ").strip()
        
        types = {"1": "Annuel", "2": "Exceptionnel", "3": "Maladie"}
        type_conge = types.get(type_choix, "Annuel")
        
        commentaire = input("Commentaire (optionnel): ").strip()
        
        succes, message = self.gestion.creer_demande_conge(
            matricule, date_debut, date_fin, type_conge, commentaire
        )
        
        if succes:
            print(f"\n✓ {message}")
        else:
            print(f"\n❌ {message}")
    
    def traiter_demandes_interactive(self):
        """Traitement interactif des demandes par le RH"""
        self.gestion.afficher_demandes_en_attente()
        
        demande_id = input("\nID de la demande à traiter (0 pour annuler): ").strip()
        
        if demande_id == "0":
            return
        
        try:
            demande_id = int(demande_id)
        except ValueError:
            print("❌ ID invalide")
            return
        
        action = input("Accepter (a) ou Refuser (r)? ").strip().lower()
        commentaire = input("Commentaire RH (optionnel): ").strip()
        
        accepter = action == "a"
        succes, message = self.gestion.traiter_demande(demande_id, accepter, commentaire)
        
        if succes:
            print(f"\n✓ {message}")
        else:
            print(f"\n❌ {message}")
    
    def consulter_historique_interactive(self):
        """Consultation interactive de l'historique"""
        matricule = input("\nMatricule de l'employé: ").strip()
        self.gestion.afficher_historique_employe(matricule)
    
    def lister_employes(self):
        """Liste tous les employés"""
        employes = self.gestion.employe_dao.lister_tous()
        
        print("\n" + "="*80)
        print("LISTE DES EMPLOYÉS")
        print("="*80)
        
        for emp in employes:
            print(f"  • {emp}")