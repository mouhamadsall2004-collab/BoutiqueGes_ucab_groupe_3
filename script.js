
// Récupération des éléments HTML
const formulaire = document.getElementById("formProduit");
const listeProduits = document.getElementById("listeProduits");

// Récupération des produits enregistrés
let produits = JSON.parse(localStorage.getItem("produits")) || [];

// Afficher les produits dans le tableau
function afficherProduits() {
    listeProduits.innerHTML = "";

    produits.forEach((produit, index) => {
        const ligne = document.createElement("tr");

        ligne.innerHTML = `
            <td>${produit.nom}</td>
            <td>${produit.achat} FCFA</td>
            <td>${produit.vente} FCFA</td>
            <td>${produit.quantite}</td>
            <td>
                <button onclick="modifierProduit(${index})">Modifier</button>
                <button onclick="supprimerProduit(${index})">Supprimer</button>
            </td>
        `;

        listeProduits.appendChild(ligne);
    });
}

// Enregistrer les produits dans le navigateur
function enregistrerProduits() {
    localStorage.setItem("produits", JSON.stringify(produits));
}

// Ajouter un produit
if (formulaire) {
    formulaire.addEventListener("submit", function(event) {
        event.preventDefault();

        const nom = document.getElementById("nom").value.trim();
        const achat = Number(document.getElementById("achat").value);
        const vente = Number(document.getElementById("vente").value);
        const quantite = Number(document.getElementById("quantite").value);

        if (nom === "" || achat < 0 || vente < 0 || quantite < 0) {
            alert("Veuillez remplir correctement les champs.");
            return;
        }

        produits.push({
            nom: nom,
            achat: achat,
            vente: vente,
            quantite: quantite
        });

        enregistrerProduits();
        afficherProduits();

        formulaire.reset();
        alert("Produit ajouté avec succès !");
    });
}

// Modifier un produit
function modifierProduit(index) {
    const produit = produits[index];

    const nouveauNom = prompt("Nouveau nom :", produit.nom);
    if (nouveauNom === null || nouveauNom.trim() === "") return;

    const nouveauAchat = prompt("Nouveau prix d'achat :", produit.achat);
    if (nouveauAchat === null || nouveauAchat.trim() === "") return;

    const nouvelVente = prompt("Nouveau prix de vente :", produit.vente);
    if (nouvelVente === null || nouvelVente.trim() === "") return;

    const nouvelleQuantite = prompt("Nouvelle quantité :", produit.quantite);
    if (nouvelleQuantite === null || nouvelleQuantite.trim() === "") return;

    if (
        !Number.isFinite(Number(nouveauAchat)) ||
        !Number.isFinite(Number(nouvelVente)) ||
        !Number.isInteger(Number(nouvelleQuantite)) ||
        Number(nouveauAchat) < 0 ||
        Number(nouvelVente) < 0 ||
        Number(nouvelleQuantite) < 0
    ) {
        alert("Veuillez saisir des valeurs numériques valides.");
        return;
    }

    produits[index] = {
        nom: nouveauNom.trim(),
        achat: Number(nouveauAchat),
        vente: Number(nouvelVente),
        quantite: Number(nouvelleQuantite)
    };

    enregistrerProduits();
    afficherProduits();
}

// Supprimer un produit
function supprimerProduit(index) {
    if (confirm("Voulez-vous vraiment supprimer ce produit ?")) {
        produits.splice(index, 1);
        enregistrerProduits();
        afficherProduits();
    }
}

// Affichage au chargement de la page
afficherProduits();
