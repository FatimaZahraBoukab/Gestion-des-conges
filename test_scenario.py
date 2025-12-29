"""
test_scenario.py
Scénario de test automatique du système de gestion des congés
"""

from database import DatabaseManager
from service import GestionConges


def scenario_test():
    """Scénario de démonstration complet"""
    print("\n" + "="*80)
    print(" "*20 + "SCÉNARIO DE TEST - GESTION DES CONGÉS")
    print("="*80 + "\n")
    
    with DatabaseManager() as db:
        # 1. Initialisation
        print("📋 Étape 1: Initialisation de la base de données")
        db.initialiser_base()
        gestion = GestionConges(db)
        
        # 2. Création d'employés
        print("\n📋 Étape 2: Création des employés")
        emp1 = gestion.creer_employe("E001", "Dupont", "Ali", "Informatique", 22)
        emp2 = gestion.creer_employe("E002", "Martin", "Sophie", "Comptabilité", 18)
        emp3 = gestion.creer_employe("E003", "Bernard", "Lucas", "RH", 25)
        print(f"  ✓ {emp1}")
        print(f"  ✓ {emp2}")
        print(f"  ✓ {emp3}")
        
        # 3. Création de demandes
        print("\n📋 Étape 3: Création de demandes de congé")
        
        # Demande valide
        s1, m1 = gestion.creer_demande_conge("E001", "2025-07-01", "2025-07-10", 
                                            "Annuel", "Vacances d'été")
        print(f"  {'✓' if s1 else '❌'} {m1}")
        
        # Demande exceptionnelle
        s2, m2 = gestion.creer_demande_conge("E002", "2025-06-15", "2025-06-17",
                                            "Exceptionnel", "Mariage")
        print(f"  {'✓' if s2 else '❌'} {m2}")
        
        # Demande maladie
        s3, m3 = gestion.creer_demande_conge("E003", "2025-05-20", "2025-05-25",
                                            "Maladie", "Grippe")
        print(f"  {'✓' if s3 else '❌'} {m3}")
        
        # Demande avec solde insuffisant
        s4, m4 = gestion.creer_demande_conge("E002", "2025-08-01", "2025-08-30",
                                            "Annuel", "Vacances longues")
        print(f"  {'✓' if s4 else '❌'} {m4}")
        
        # Demande avec dates invalides
        s5, m5 = gestion.creer_demande_conge("E001", "2025-09-15", "2025-09-10",
                                            "Annuel", "Test dates invalides")
        print(f"  {'✓' if s5 else '❌'} {m5}")
        
        # 4. Affichage des demandes en attente
        print("\n📋 Étape 4: Demandes en attente")
        gestion.afficher_demandes_en_attente()
        
        # 5. Traitement des demandes
        print("\n📋 Étape 5: Traitement des demandes par le RH")
        
        # Accepter la demande 1 (10 jours annuels)
        s6, m6 = gestion.traiter_demande(1, True, "Approuvé")
        print(f"  {'✓' if s6 else '❌'} Demande #1: {m6}")
        
        # Accepter la demande 2 (congé exceptionnel - 0 jours déduits)
        s7, m7 = gestion.traiter_demande(2, True, "Approuvé - congé exceptionnel")
        print(f"  {'✓' if s7 else '❌'} Demande #2: {m7}")
        
        # Refuser la demande 3 (maladie)
        s8, m8 = gestion.traiter_demande(3, False, "Certificat médical manquant")
        print(f"  {'✓' if s8 else '❌'} Demande #3: {m8}")
        
        # 6. Affichage des soldes finaux et historiques
        print("\n📋 Étape 6: Soldes finaux et historiques")
        gestion.afficher_historique_employe("E001")
        gestion.afficher_historique_employe("E002")
        gestion.afficher_historique_employe("E003")
        
        # 7. Démonstration du polymorphisme
        print("\n📋 Étape 7: Démonstration du polymorphisme")
        print("\nCréation de 3 types de congés différents pour montrer le comportement polymorphe:")
        
        # Congé annuel : tous les jours déduits
        s9, m9 = gestion.creer_demande_conge("E003", "2025-10-01", "2025-10-05",
                                            "Annuel", "Test polymorphisme annuel")
        print(f"  • Annuel (5 jours): {m9}")
        
        # Congé exceptionnel : aucun jour déduit
        s10, m10 = gestion.creer_demande_conge("E003", "2025-10-10", "2025-10-12",
                                              "Exceptionnel", "Test polymorphisme exceptionnel")
        print(f"  • Exceptionnel (3 jours): {m10}")
        
        # Congé maladie : 3 premiers jours gratuits
        s11, m11 = gestion.creer_demande_conge("E003", "2025-10-20", "2025-10-26",
                                              "Maladie", "Test polymorphisme maladie")
        print(f"  • Maladie (7 jours, 4 déduits): {m11}")
        
        print("\n" + "="*80)
        print(" "*25 + "FIN DU SCÉNARIO DE TEST")
        print("="*80 + "\n")


if __name__ == "__main__":
    scenario_test()