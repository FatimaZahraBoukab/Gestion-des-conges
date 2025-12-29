"""
dao.py
Data Access Objects pour l'accès aux données
"""

import sqlite3
from typing import List, Optional, Tuple
from models import Employe, DemandeConge, CongeAnnuel, CongeExceptionnel, CongeMaladie
from database import DatabaseManager


class EmployeDAO:
    """Data Access Object pour les employés"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def ajouter(self, employe: Employe) -> int:
        """Ajoute un employé en base et retourne son ID"""
        try:
            cursor = self.db.conn.cursor()
            cursor.execute(
                """INSERT INTO employes (matricule, nom, prenom, service, solde_conges)
                   VALUES (?, ?, ?, ?, ?)""",
                (employe.matricule, employe.nom, employe.prenom, 
                 employe.service, employe.solde_conges)
            )
            self.db.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            raise ValueError(f"Un employé avec le matricule {employe.matricule} existe déjà")
    
    def trouver_par_id(self, employe_id: int) -> Optional[Employe]:
        """Recherche un employé par son ID"""
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM employes WHERE id = ?", (employe_id,))
        row = cursor.fetchone()
        
        if row:
            return Employe(
                matricule=row["matricule"],
                nom=row["nom"],
                prenom=row["prenom"],
                service=row["service"],
                solde_conges=row["solde_conges"],
                id_employe=row["id"]
            )
        return None
    
    def trouver_par_matricule(self, matricule: str) -> Optional[Employe]:
        """Recherche un employé par son matricule"""
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM employes WHERE matricule = ?", (matricule,))
        row = cursor.fetchone()
        
        if row:
            return Employe(
                matricule=row["matricule"],
                nom=row["nom"],
                prenom=row["prenom"],
                service=row["service"],
                solde_conges=row["solde_conges"],
                id_employe=row["id"]
            )
        return None
    
    def lister_tous(self) -> List[Employe]:
        """Liste tous les employés"""
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM employes ORDER BY nom, prenom")
        
        employes = []
        for row in cursor.fetchall():
            employes.append(Employe(
                matricule=row["matricule"],
                nom=row["nom"],
                prenom=row["prenom"],
                service=row["service"],
                solde_conges=row["solde_conges"],
                id_employe=row["id"]
            ))
        return employes
    
    def mettre_a_jour_solde(self, employe_id: int, nouveau_solde: int):
        """Met à jour le solde de congés d'un employé"""
        if nouveau_solde < 0:
            raise ValueError("Le solde ne peut pas être négatif")
        
        cursor = self.db.conn.cursor()
        cursor.execute(
            "UPDATE employes SET solde_conges = ? WHERE id = ?",
            (nouveau_solde, employe_id)
        )
        self.db.conn.commit()


class DemandeCongeDAO:
    """Data Access Object pour les demandes de congé"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def ajouter(self, demande: DemandeConge) -> int:
        """Ajoute une demande en base"""
        cursor = self.db.conn.cursor()
        cursor.execute(
            """INSERT INTO demandes_conge 
               (employe_id, date_debut, date_fin, type_conge, statut, commentaire)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (demande.employe_id, demande.date_debut, demande.date_fin,
             demande.get_type_conge(), demande.statut, demande.commentaire)
        )
        self.db.conn.commit()
        return cursor.lastrowid
    
    def trouver_par_id(self, demande_id: int) -> Optional[DemandeConge]:
        """Recherche une demande par son ID"""
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM demandes_conge WHERE id = ?", (demande_id,))
        row = cursor.fetchone()
        
        if row:
            return self._creer_demande_depuis_row(row)
        return None
    
    def lister_par_employe(self, employe_id: int) -> List[DemandeConge]:
        """Liste toutes les demandes d'un employé"""
        cursor = self.db.conn.cursor()
        cursor.execute(
            "SELECT * FROM demandes_conge WHERE employe_id = ? ORDER BY date_debut DESC",
            (employe_id,)
        )
        
        return [self._creer_demande_depuis_row(row) for row in cursor.fetchall()]
    
    def lister_par_statut(self, statut: str) -> List[Tuple[DemandeConge, Employe]]:
        """Liste les demandes par statut avec les infos employé"""
        cursor = self.db.conn.cursor()
        cursor.execute(
            """SELECT d.*, e.matricule, e.nom, e.prenom, e.service, e.solde_conges
               FROM demandes_conge d
               JOIN employes e ON d.employe_id = e.id
               WHERE d.statut = ?
               ORDER BY d.date_debut""",
            (statut,)
        )
        
        resultats = []
        for row in cursor.fetchall():
            demande = self._creer_demande_depuis_row(row)
            employe = Employe(
                matricule=row["matricule"],
                nom=row["nom"],
                prenom=row["prenom"],
                service=row["service"],
                solde_conges=row["solde_conges"],
                id_employe=row["employe_id"]
            )
            resultats.append((demande, employe))
        
        return resultats
    
    def mettre_a_jour_statut(self, demande_id: int, nouveau_statut: str, commentaire: str = ""):
        """Met à jour le statut d'une demande"""
        cursor = self.db.conn.cursor()
        cursor.execute(
            "UPDATE demandes_conge SET statut = ?, commentaire = ? WHERE id = ?",
            (nouveau_statut, commentaire, demande_id)
        )
        self.db.conn.commit()
    
    def _creer_demande_depuis_row(self, row) -> DemandeConge:
        """Fabrique une instance de demande selon son type"""
        type_conge = row["type_conge"]
        
        if type_conge == "Annuel":
            classe = CongeAnnuel
        elif type_conge == "Exceptionnel":
            classe = CongeExceptionnel
        elif type_conge == "Maladie":
            classe = CongeMaladie
        else:
            raise ValueError(f"Type de congé inconnu: {type_conge}")
        
        return classe(
            employe_id=row["employe_id"],
            date_debut=row["date_debut"],
            date_fin=row["date_fin"],
            statut=row["statut"],
            commentaire=row["commentaire"],
            id_demande=row["id"]
        )