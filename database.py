"""
database.py
Gestion de la connexion et initialisation de la base de données
"""

import sqlite3


class DatabaseManager:
    """Gère la connexion et les opérations de base de données"""
    
    def __init__(self, db_name: str = "conges.db"):
        self.db_name = db_name
        self.conn = None
    
    def connect(self):
        """Établit la connexion à la base de données"""
        self.conn = sqlite3.connect(self.db_name)
        self.conn.row_factory = sqlite3.Row
    
    def close(self):
        """Ferme la connexion"""
        if self.conn:
            self.conn.close()
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
    
    def initialiser_base(self):
        """Crée les tables si elles n'existent pas"""
        cursor = self.conn.cursor()
        
        # Table employes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                matricule TEXT UNIQUE NOT NULL,
                nom TEXT NOT NULL,
                prenom TEXT NOT NULL,
                service TEXT,
                solde_conges INTEGER NOT NULL
            )
        """)
        
        # Table demandes_conge
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS demandes_conge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employe_id INTEGER NOT NULL,
                date_debut TEXT NOT NULL,
                date_fin TEXT NOT NULL,
                type_conge TEXT NOT NULL,
                statut TEXT NOT NULL,
                commentaire TEXT,
                FOREIGN KEY (employe_id) REFERENCES employes(id)
            )
        """)
        
        self.conn.commit()
        print("✓ Base de données initialisée avec succès")