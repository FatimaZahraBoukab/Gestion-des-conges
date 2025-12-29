"""
main.py
Point d'entrée principal de l'application de gestion des congés

Usage:
    python main.py          # Lance l'interface interactive
    python main.py --test   # Exécute le scénario de test automatique
"""

import sys
from interface import InterfaceConsole
from test_scenario import scenario_test


def main():
    """Point d'entrée principal"""
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        # Mode test automatique
        scenario_test()
    else:
        # Mode interactif
        interface = InterfaceConsole()
        interface.demarrer()


if __name__ == "__main__":
    main()