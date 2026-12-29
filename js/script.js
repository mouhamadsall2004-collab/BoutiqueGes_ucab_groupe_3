
console.log("Bienvenue sur BoutiqueGest UCAB !");

// Récupérer les produits enregistrés
let produits = JSON.parse(localStorage.getItem("produits")) || [];

// Récupérer le formulaire
const formulaire = document.getElementById("formProduit");

// Vérifier si le formulaire existe
if (formulaire) {

    afficherProduits();

    formulaire.addEventListener("submit", function(e) {

        e.preventDefault();

        const nom = document.getElementById("nom").value;
        const achat = Number(document.getElementById("achat").value);
        const vente = Number(document.getElementById("vente").value);
        const quantite = Number(document.getElementById("quantite").value);

        if (achat < 0 || vente < 0 || quantite < 0) {
            alert("Les valeurs ne peuvent pas être négatives.");
            return;
        }

        const produit = {
            id: Date.now(),
            nom: nom,
            achat: achat,
            vente: vente,
            quantite: quantite
        };

        produits.push(produit);

        sauvegarderProduits();
        afficherProduits();

        formulaire.reset();

        alert("Produit ajouté avec succès !");
    });
}

// Enregistrer les produits
function sauvegarderProduits() {
    localStorage.setItem("produits", JSON.stringify(produits));
}

// Afficher les produits
function afficherProduits() {

    const liste = document.getElementById("listeProduits");

    if (!liste) return;

    liste.innerHTML = "";

    produits.forEach(function(produit) {

        const ligne = document.createElement("tr");

        const cellules = [
            produit.nom,
            produit.achat + " FCFA",
            produit.vente + " FCFA",
            produit.quantite
        ];

        cellules.forEach(function(valeur) {
            const cellule = document.createElement("td");
            cellule.textContent = valeur;
            ligne.appendChild(cellule);
        });

        const celluleAction = document.createElement("td");
        const bouton = document.createElement("button");

        bouton.textContent = "Supprimer";

        bouton.addEventListener("click", function() {
            supprimerProduit(produit.id);
        });

        celluleAction.appendChild(bouton);
        ligne.appendChild(celluleAction);

        liste.appendChild(ligne);
    });
}

// Supprimer un produit
function supprimerProduit(id) {

    produits = produits.filter(function(produit) {
        return produit.id !== id;
    });

    sauvegarderProduits();
    afficherProduits();
}
