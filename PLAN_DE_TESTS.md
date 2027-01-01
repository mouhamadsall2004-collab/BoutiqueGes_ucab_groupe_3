# Plan de tests — BoutiqueGest
Résultats d'une exécution automatisée du 29/12/2026 (client de test Flask). À rejouer par le groupe avant signature du PV.

| ID | Story | Scénario | Résultat attendu | Résultat |
|---|---|---|---|---|
| T01 | US1 | Connexion avec identifiants valides | Accès au tableau de bord | Réussi |
| T02 | US1 | Connexion avec mot de passe erroné | Message d'erreur, accès refusé | Réussi |
| T03 | US2 | Ajout d'un produit à référence unique | Produit enregistré | Réussi |
| T04 | US2 | Ajout d'une référence déjà existante | Refus avec message | Réussi |
| T05 | US3 | Entrée en stock de quantité positive (+5) | Stock augmenté, mouvement historisé | Réussi |
| T06 | US3 | Entrée en stock de quantité nulle | Refus, stock inchangé | Réussi |
| T07 | US4 | Vente avec stock suffisant | Vente enregistrée, stock décrémenté | Réussi |
| T08 | US4 | Vente supérieure au stock | Refus, stock inchangé | Réussi |
| T09 | US5 | Quantité inférieure ou égale au seuil | Produit dans les alertes | Réussi |
| T10 | US5 | Quantité supérieure au seuil | Produit absent des alertes | Réussi |
