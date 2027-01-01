# Fiches d'anomalies — BoutiqueGest (constatées le 29/12/2026)

| ID | Reproduction | Obtenu | Attendu | Gravité | Priorité | Responsable | Statut |
|---|---|---|---|---|---|---|---|
| BUG-01 | Envoyer une requête POST /products/1/edit avec un prix d'achat de -1 | Erreur serveur 500 | Refus avec message | Haute | Haute | Nianga Sall | Ouverte |
| BUG-02 | Ajouter un produit avec un prix d'achat de -5 en contournant le contrôle du navigateur | Message « Référence déjà utilisée » | Message « Données invalides » | Faible | Moyenne | Amadou Gueye | Ouverte |
| BUG-03 | Envoyer POST /products/1/edit avec un nom vide | Modification acceptée, nom effacé | Refus | Moyenne | Haute | Nianga Sall | Ouverte |
| BUG-04 | Ouvrir la page Produits et chercher à modifier un produit | Aucun formulaire de modification | Formulaire de modification (US2) | Moyenne | Haute | Amadou Gueye | Ouverte |
| BUG-05 | Ouvrir la page de connexion / lire app.py | Mot de passe de démonstration visible | Aucun mot de passe dans l'interface ni dans le code | Haute | Haute | Nianga Sall | Ouverte |
