import csv
import os
import sys

listeGlobale = []

noms_colonnes = []

NOM_FICHIER_CSV = 'displayDNS.csv'

try:
    script_path = os.path.abspath(sys.argv[0])
except IndexError:
    script_path = os.getcwd()

script_dir = os.path.dirname(script_path)
chemin_complet_csv = os.path.join(script_dir, NOM_FICHIER_CSV)

INDEX_TYPE = 1
INDEX_DUREE_VIE = 2
INDEX_ENREGISTREMENT = 5


def lire_et_initialiser_donnees(chemin_fichier):
    """
    Rédige le code pour lire le fichier csv fourni en utilisant le chemin absolu.
    Crée une liste pour chaque ligne et l'ajoute à la listeGlobale.
    """
    global listeGlobale, noms_colonnes
    listeGlobale = []
    total_lignes = 0

    print(f"Tentative de lecture du fichier : {chemin_fichier}")

    try:
        with open(chemin_fichier, 'r', encoding='utf-8') as fichier:
            reader = csv.reader(fichier)

            try:
                noms_colonnes = next(reader)
                noms_colonnes = [col.strip() for col in noms_colonnes]
            except StopIteration:
                print("Le fichier est vide (pas d'en-tête).")
                return

            for ligne_lue in reader:
                print('*', end='', flush=True)

                liste_par_ligne = [element.strip() for element in ligne_lue]
                listeGlobale.append(liste_par_ligne)
                total_lignes += 1

            print(f"\n--- Lecture terminée ---")
            print(f"Total de lignes de données lues (hors en-tête) : {total_lignes}")

    except FileNotFoundError:
        print(f"\nERREUR: Le fichier '{chemin_fichier}' n'a pas été trouvé. ")
        print("Vérifiez le nom du fichier ('displayDNS.csv') et que le script a les permissions de lecture.")
    except UnicodeDecodeError:
        print("\nERREUR: Problème d'encodage. Veuillez vérifier l'encodage de votre fichier CSV. Essayer 'latin-1' ou 'cp1252'.")
    except Exception as e:
        print(f"\nUne erreur est survenue lors de la lecture du fichier : {e}")


def parcourir_liste(liste_a_parcourir):
    """Affiche l'ensemble des listes présentes."""
    print(f"\n--- Affichage de l'ensemble des {len(liste_a_parcourir)} enregistrements ---")
    for i, ligne in enumerate(liste_a_parcourir):
        print(f"Ligne {i+1}: {ligne}")


def fonctionEgale(liste_globale, numCol, filtre):
    """Filtre les lignes où la valeur de 'numCol' est égale à 'filtre'."""
    resultats = []
    if not 0 <= numCol < len(noms_colonnes):
        print(f"Erreur: Numéro de colonne {numCol} invalide.")
        return resultats

    nom_colonne = noms_colonnes[numCol]
    print(f"\n--- Filtre ÉGALITÉ: {nom_colonne} (Index {numCol}) est égal à '{filtre}' ---")

    for ligne in liste_globale:
        if ligne[numCol].strip().lower() == str(filtre).strip().lower():
            print(ligne)
            resultats.append(ligne)

    print(f"Nombre de résultats trouvés : {len(resultats)}")
    return resultats


def fonctionSup(liste_globale, numCol, seuil):
    """Filtre les lignes où la valeur de 'numCol' est supérieure à 'seuil'."""
    resultats = []
    if not 0 <= numCol < len(noms_colonnes):
        print(f"Erreur: Numéro de colonne {numCol} invalide.")
        return resultats

    nom_colonne = noms_colonnes[numCol]
    print(f"\n--- Filtre SUPÉRIEUR: {nom_colonne} (Index {numCol}) est supérieur à {seuil} ---")

    try:
        seuil_int = int(seuil)
    except ValueError:
        print("Erreur: Le seuil doit être une valeur numérique.")
        return resultats

    for ligne in liste_globale:
        try:
            valeur = int(ligne[numCol].strip())
            if valeur > seuil_int:
                print(ligne)
                resultats.append(ligne)
        except ValueError:
            continue

    print(f"Nombre de résultats trouvés : {len(resultats)}")
    return resultats


def fonctionPlage(liste_globale, numCol, seuil_min=None, seuil_max=None):
    """Filtre les lignes où la valeur de 'numCol' est dans la plage définie."""
    resultats = []

    if not (seuil_min is not None or seuil_max is not None):
        print("Erreur: Au moins un seuil (min ou max) doit être fourni.")
        return resultats

    if not 0 <= numCol < len(noms_colonnes):
        print(f"Erreur: Numéro de colonne {numCol} invalide.")
        return resultats

    nom_colonne = noms_colonnes[numCol]

    if seuil_min is not None and seuil_max is not None:
        plage_str = f"entre {seuil_min} et {seuil_max} (compris)"
    elif seuil_min is not None:
        plage_str = f"supérieure ou égale à {seuil_min}"
    elif seuil_max is not None:
        plage_str = f"inférieure ou égale à {seuil_max}"

    print(f"\n--- Filtre PLAGE: {nom_colonne} (Index {numCol}) {plage_str} ---")

    try:
        s_min = int(seuil_min) if seuil_min is not None else None
        s_max = int(seuil_max) if seuil_max is not None else None
    except ValueError:
        print("Erreur: Les valeurs de seuil doivent être numériques.")
        return resultats

    for ligne in liste_globale:
        try:
            valeur = int(ligne[numCol].strip())

            condition_min = (s_min is None) or (valeur >= s_min)
            condition_max = (s_max is None) or (valeur <= s_max)

            if condition_min and condition_max:
                print(ligne)
                resultats.append(ligne)
        except ValueError:
            continue

    print(f"Nombre de résultats trouvés : {len(resultats)}")
    return resultats


def creer_fichier(liste_globale, nom_fichier, fonction_filtre, *args):
    """Génère un fichier CSV à partir des résultats filtrés."""
    print(f"\n--- Préparation à la génération du fichier '{nom_fichier}' ---")

    original_stdout = sys.stdout
    sys.stdout = open(os.devnull, 'w')

    try:
        donnees_a_ecrire = fonction_filtre(liste_globale, *args)
    finally:
        sys.stdout.close()
        sys.stdout = original_stdout

    print(f"Filtrage terminé. {len(donnees_a_ecrire)} lignes sélectionnées.")

    lignes_ecrites = 0
    try:
        with open(os.path.join(script_dir, nom_fichier), 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)

            if noms_colonnes:
                writer.writerow(noms_colonnes)

            for ligne in donnees_a_ecrire:
                writer.writerow(ligne)
                lignes_ecrites += 1

        print(f"\nFichier créé avec succès : '{nom_fichier}'")
        print(f"Chemin de sortie : {os.path.join(script_dir, nom_fichier)}")
        print(f"Nombre de lignes écrites (hors en-tête) : {lignes_ecrites}")

    except Exception as e:
        print(f"Erreur lors de l'écriture du fichier : {e}")


print("\n=======================================================")
print("  ÉTAPE 1 : LECTURE DU FICHIER ET INITIALISATION (2.1)  ")
print("=======================================================")

lire_et_initialiser_donnees(chemin_complet_csv)

if not listeGlobale:
    print("\nLe script s'arrête car il n'y a pas de données à traiter.")
else:
    print("\n=======================================================")
    print("      ÉTAPE 2 : DÉMONSTRATION DES FONCTIONNALITÉS (3) ")
    print("=======================================================")

    print("\n################ SCÉNARIO 1 : Parcours de la listeGlobale ################")
    parcourir_liste(listeGlobale)

    print("\n################ SCÉNARIO 2 : fonctionEgale (Enregistrement DNS = 'PTR') ################")
    fonctionEgale(listeGlobale, INDEX_ENREGISTREMENT, 'PTR')

    print("\n################ SCÉNARIO 3 : fonctionSup (Durée de vie > 10000) ################")
    fonctionSup(listeGlobale, INDEX_DUREE_VIE, 10000)

    print("\n################ SCÉNARIO 4 : fonctionPlage (Durée de vie entre 700 et 1000) ################")
    fonctionPlage(listeGlobale, INDEX_DUREE_VIE, seuil_min=700, seuil_max=1000)

    print("\n################ SCÉNARIO 5 : Création de fichier (Enregistrements PTR) ################")
    creer_fichier(
        listeGlobale,
        "enregistrements_ptr_filtre.csv",
        fonctionEgale,
        INDEX_ENREGISTREMENT,
        'PTR'
    )

    print("\n################ SCÉNARIO 6 : Création de fichier (Durée de vie longue > 1381) ################")
    creer_fichier(
        listeGlobale,
        "duree_vie_longue.csv",
        fonctionPlage,
        INDEX_DUREE_VIE,
        1381,
        None
    )

    print("\n=======================================================")
    print("                  FIN DES SCÉNARIOS                    ")
    print("=======================================================")