# Blackjack — Jeu de cartes en Python

**Projet MIAGE APC — Université Toulouse 1 Capitole**  
**Auteurs :** WANG Yanhua, Wang Yingfei  
**Version de référence :** V5.0 — reconstitution et correction du code

Un jeu de Blackjack jouable dans le terminal, développé en Python avec une approche de programmation structurée. Plusieurs joueurs humains et robots peuvent jouer dans la même partie. Le programme gère le sabot, les mises, la distribution, les décisions des joueurs, le tour du croupier, les paiements et la sauvegarde.

> **À propos de cette version :** ce dépôt contient une reconstitution jouable établie à partir du code visible dans les captures et des documents de conception du projet. Les parties du code source qui n'étaient pas intégralement disponibles ont été complétées à partir de la logique décrite dans ces documents. Il ne s'agit donc pas d'une copie certifiée du fichier Python original remis en novembre 2025.

---

## Sommaire

- [1. Présentation du jeu](#1-présentation-du-jeu)
- [2. Règles et paramètres](#2-règles-et-paramètres)
- [3. Lancer le programme](#3-lancer-le-programme)
- [4. Déroulement complet d'une manche](#4-déroulement-complet-dune-manche)
- [5. Architecture et choix de conception](#5-architecture-et-choix-de-conception)
- [6. Structure des données](#6-structure-des-données)
- [7. Description des fonctions](#7-description-des-fonctions)
- [8. Stratégies des robots](#8-stratégies-des-robots)
- [9. Calcul des points et cas particuliers](#9-calcul-des-points-et-cas-particuliers)
- [10. Paiement et gestion du bankroll](#10-paiement-et-gestion-du-bankroll)
- [11. Sauvegarde et chargement](#11-sauvegarde-et-chargement)
- [12. Bibliothèques et techniques Python](#12-bibliothèques-et-techniques-python)
- [13. Limites connues et évolutions possibles](#13-limites-connues-et-évolutions-possibles)

---

## 1. Présentation du jeu

Le projet reproduit le fonctionnement général d'une partie de Blackjack dans une interface textuelle. Chaque joueur joue contre le croupier ; les joueurs ne se comparent pas directement entre eux.

Le programme cherche à rester lisible et modulaire. La logique est organisée en fonctions qui partagent un dictionnaire central nommé `game_info`. Les cartes sont représentées par des tuples, les joueurs par des dictionnaires et les collections de cartes ou de joueurs par des listes.

### Fonctionnalités principales

- De 1 à 5 joueurs au total, avec une combinaison de joueurs humains et de robots.
- Un sabot constitué de 6 jeux de 52 cartes, soit 312 cartes.
- Un bankroll initial de 100 unités pour chaque joueur.
- Trois niveaux de stratégie pour les robots.
- Trois actions possibles : Hit (`H`), Stand (`S`) et Double (`D`).
- Calcul automatique de la valeur des As (1 ou 11).
- Gestion du Blackjack naturel, du Bust et du Soft 17 du croupier.
- Paiement du Blackjack à 3:2.
- Sauvegarde et reprise d'une partie avec `pickle`.

---

## 2. Règles et paramètres

Les principaux paramètres sont regroupés au début du fichier Python :

| Constante | Valeur | Signification |
|---|---:|---|
| `NB_DECKS` | 6 | Nombre de jeux de cartes dans le sabot |
| `MAX_PLAYERS` | 5 | Nombre maximal de joueurs |
| `INITIAL_BANKROLL` | 100 | Argent initial de chaque joueur |
| `MIN_BET` | 1 | Mise minimale |
| `CUT_CARD_THRESHOLD` | 50 | Seuil de renouvellement du sabot |
| `SAVE_FILE` | `game_info.pkl` | Nom du fichier de sauvegarde |

### Valeur des cartes

| Carte | Valeur |
|---|---:|
| 2 à 10 | Valeur indiquée sur la carte |
| J, Q, K | 10 |
| A | 1 ou 11, selon le total de la main |

### Actions du joueur

- **Hit (`H`)** : tirer une carte supplémentaire.
- **Stand (`S`)** : conserver sa main et terminer son tour.
- **Double (`D`)** : doubler la mise, tirer une seule carte supplémentaire, puis terminer son tour.

Dans cette version, le Double est proposé lorsque le joueur possède exactement deux cartes et que son bankroll est au moins égal à sa mise actuelle.

### Règle du croupier

Le croupier tire lorsque son total est inférieur à 17. Le programme applique également la règle **Hit Soft 17 (H17)** : lorsque le croupier possède un Soft 17 (un total de 17 avec un As compté pour 11), il tire une nouvelle carte.

### Règles non implémentées

Les actions Split, Surrender et Insurance ne sont pas disponibles dans cette version.

---

## 3. Lancer le programme

### Prérequis

- Python 3
- Aucun paquet externe à installer : le programme utilise uniquement des modules de la bibliothèque standard.

### Exécution

Placez `blackjack_reconstitue_v5.py` dans votre dossier de projet, ouvrez un terminal dans ce dossier, puis exécutez :

```bash
python blackjack_reconstitue_v5.py
```

Sur certains systèmes, la commande peut être :

```bash
python3 blackjack_reconstitue_v5.py
```

### Menu principal

Le programme affiche quatre choix :

1. **Nouvelle partie** : configure les joueurs et commence une nouvelle partie.
2. **Charger une partie** : lit le fichier `game_info.pkl`, s'il existe.
3. **Lire les règles** : affiche un rappel des règles et des commandes.
4. **Quitter** : ferme le programme.

### Configuration d'une nouvelle partie

Le programme demande le nombre de joueurs humains et le nombre de robots. Le total doit être compris entre 1 et 5.

Pour chaque joueur humain, un nom est demandé. Pour chaque robot, le niveau de difficulté doit être choisi entre 1 et 3. Chaque joueur commence avec 100 unités.

---

## 4. Déroulement complet d'une manche

La fonction `game_start(game_info)` contrôle le cycle principal. Elle appelle les fonctions spécialisées dans l'ordre nécessaire.

```text
main()
 ├── Nouvelle partie
 │    └── initial_game()
 │         ├── Configuration des joueurs
 │         └── build_shoe()
 │
 └── game_start(game_info) — boucle des manches
      ├── Vérifier le sabot
      ├── print_state()
      ├── betting()
      ├── dealing_all()
      ├── print_state() — carte du croupier masquée
      ├── player_round()
      ├── dealer_round()
      ├── print_state() — main du croupier révélée
      ├── payout()
      ├── clean()
      └── Sauvegarder / Continuer / Quitter
```

### Étape 1 — Vérification du sabot

Avant le début d'une manche, le programme vérifie le nombre de cartes restantes. Si le sabot contient moins de 50 cartes, il est reconstruit et mélangé.

La fonction `ensure_shoe(game_info, min_needed=1)` est aussi appelée avant les tirages. Elle vérifie que le sabot est suffisamment rempli selon le seuil défini par le programme. Dans cette implémentation, le seuil effectif est `max(CUT_CARD_THRESHOLD, min_needed)` : un sabot qui passe sous 50 cartes est donc renouvelé avant le tirage suivant.

Cette vérification protège les opérations de retrait de carte avec `pop(0)`.

### Étape 2 — Affichage et mises

`print_state()` affiche les soldes, les mises, les cartes et les points. Ensuite, `betting()` demande à chaque joueur de définir sa mise.

- Le joueur humain saisit un montant.
- Le robot calcule automatiquement sa mise à partir de son bankroll.
- La saisie humaine est vérifiée : elle doit être numérique, au moins égale à 1 et ne pas dépasser le bankroll disponible.

La mise est enregistrée dans `p["bet"]`.

### Étape 3 — Distribution initiale

`dealing_all()` distribue deux cartes à chaque joueur qui a une mise positive et deux cartes au croupier. La distribution se fait en deux passages : une carte par joueur puis une carte au croupier à chaque passage.

Chaque carte est retirée du début de la liste du sabot avec :

```python
draw_card = game_info["card_lst"].pop(0)
```

La deuxième carte du croupier est ensuite masquée dans l'affichage pour conserver le principe de la carte cachée.

À la fin de la distribution, le programme détecte les Blackjacks naturels et les éventuels dépassements de 21.

### Étape 4 — Tour des joueurs

`player_round()` parcourt les joueurs dans l'ordre.

- Un joueur ayant déjà un Blackjack naturel ou un Bust ne prend pas de nouvelle décision.
- Un joueur humain voit l'état de la table et saisit `H`, `S` ou, si les conditions sont remplies, `D`.
- Un robot reçoit une décision de `robot_command()` selon son niveau.
- Après un Hit, le total est recalculé.
- Si le total dépasse 21, le joueur est en Bust et son tour s'arrête.
- Si le joueur choisit Double, sa mise est doublée, une seule carte est tirée et son tour se termine.

### Étape 5 — Tour du croupier

`dealer_round()` applique automatiquement la règle du croupier :

1. Le total est calculé.
2. Si le croupier a déjà un Blackjack ou atteint 21, son tour s'arrête.
3. Il tire si son total est inférieur à 17.
4. Il tire également sur Soft 17.
5. Il s'arrête sur les autres totaux de 17 ou plus.

### Étape 6 — Résultat et nettoyage

`payout()` compare chaque main au résultat du croupier et ajuste le bankroll.

`clean()` vide ensuite les mains, remet les mises et les indicateurs à zéro, puis augmente le numéro de manche. Le sabot et les bankrolls sont conservés pour la manche suivante.

À la fin de la manche, le programme propose :

- `S` : sauvegarder et revenir au menu principal ;
- `C` : continuer avec la manche suivante ;
- `E` : quitter la partie et revenir au menu principal.

---

## 5. Architecture et choix de conception

### 5.1 Programmation structurée

Le programme utilise une approche procédurale : les responsabilités sont réparties entre des fonctions, sans créer de classes Python.

Ce choix correspond à l'organisation initiale du projet et permet de suivre le déroulement du jeu étape par étape.

### 5.2 Un dictionnaire central : `game_info`

`game_info` regroupe l'état général de la partie. Les fonctions reçoivent ce dictionnaire en paramètre et lisent ou modifient les données nécessaires.

Cela évite de transmettre séparément le sabot, les joueurs, la main du croupier et le numéro de manche à chaque fonction.

### 5.3 Séparation des responsabilités

Les fonctions ont des rôles distincts :

- initialisation et sabot ;
- affichage ;
- mises et distribution ;
- décisions des joueurs ;
- stratégie du croupier ;
- calcul des résultats ;
- sauvegarde et nettoyage.

La boucle principale orchestre ces fonctions sans contenir elle-même tous les détails des règles.

### 5.4 Structures Python utilisées

- **Dictionnaire (`dict`)** : stocker les données de la partie et les informations de chaque joueur.
- **Liste (`list`)** : stocker le sabot, les joueurs et les cartes d'une main.
- **Tuple (`tuple`)** : représenter une carte avec son rang et sa couleur.
- **Booléen (`bool`)** : mémoriser les états Blackjack et Bust.
- **Boucles `for` et `while`** : parcourir les joueurs, distribuer les cartes et répéter les décisions.
- **Conditions `if / elif / else`** : appliquer les règles et contrôler les actions.

---

## 6. Structure des données

### 6.1 Dictionnaire `game_info`

```python
game_info = {
    "card_lst": [],              # Cartes restantes dans le sabot
    "player_status": [],          # Liste des joueurs
    "dealer_hand": [],            # Main du croupier
    "round": 1,                   # Numéro de la manche
    "dealer_blackjack": False,    # Blackjack naturel du croupier
    "dealer_bust": False          # Dépassement de 21 du croupier
}
```

### 6.2 Dictionnaire d'un joueur

```python
player = {
    "name": "Alice",
    "is_player": True,            # True : humain ; False : robot
    "robot_level": 0,             # Niveau du robot (1 à 3)
    "bankroll": 100,              # Argent disponible
    "bet": 0,                     # Mise de la manche
    "player_hand": [],            # Cartes du joueur
    "is_blackjack": False,        # Blackjack naturel
    "is_bust": False              # Total supérieur à 21
}
```

Pour un joueur humain, `is_player` vaut `True`. Pour un robot, `is_player` vaut `False` et `robot_level` contient son niveau.

### 6.3 Représentation d'une carte

Une carte est un tuple :

```python
("A", "♠")
("10", "♥")
("K", "♦")
```

Le premier élément représente le rang de la carte et le deuxième sa couleur.

Cette représentation est simple et permet d'accéder au rang avec `card[0]` et à la couleur avec `card[1]`.

---

## 7. Description des fonctions

| Fonction | Responsabilité |
|---|---|
| `build_shoe()` | Créer 312 cartes et mélanger le sabot. |
| `ensure_shoe(game_info, min_needed=1)` | Renouveler le sabot lorsque le seuil de cartes restantes est atteint. |
| `initial_game()` | Demander la composition de la table et créer `game_info`. |
| `game_readme()` | Afficher les règles du jeu. |
| `print_state(game_info, hide_first)` | Afficher les joueurs, les points et les cartes ; masquer la carte cachée du croupier si nécessaire. |
| `betting(game_info)` | Recueillir les mises humaines et calculer les mises des robots. |
| `dealing_all(game_info)` | Distribuer les deux cartes initiales. |
| `cal_points(hand)` | Calculer le total d'une main en gérant les As. |
| `is_soft(hand)` | Détecter une main contenant encore un As compté pour 11. |
| `is_blackjack(hand)` | Détecter un Blackjack naturel avec exactement deux cartes et un total de 21. |
| `card_value(card)` | Convertir la carte visible du croupier en valeur numérique pour la stratégie robot. |
| `robot_command(hand, dealer_card, valid, robot_level)` | Choisir une action automatique selon le niveau du robot. |
| `player_round(game_info)` | Gérer les décisions des joueurs humains et robots. |
| `dealer_round(game_info)` | Faire jouer automatiquement le croupier selon la règle H17. |
| `payout(game_info)` | Comparer les mains et mettre à jour les bankrolls. |
| `clean(game_info)` | Réinitialiser les données temporaires de la manche. |
| `save_game(game_info)` | Sérialiser et enregistrer l'état de la partie avec `pickle`. |
| `load_game()` | Charger et vérifier une sauvegarde. |
| `game_start(game_info)` | Orchestrer le déroulement des manches. |
| `main()` | Afficher le menu principal et orienter l'utilisateur. |

---

## 8. Stratégies des robots

La fonction `robot_command()` renvoie une action parmi celles autorisées (`H`, `S` et éventuellement `D`).

| Niveau | Logique implémentée |
|---|---|
| Niveau 1 — Aléatoire | Choisit `H` ou `S` avec une probabilité de 50 % pour chaque action. |
| Niveau 2 — Simple | Tire avec 11 points ou moins ; entre 12 et 16, tire si la carte visible du croupier vaut au moins 6, sinon reste ; reste à partir de 17. |
| Niveau 3 — Avancé | Applique la logique du niveau 2, mais choisit `D` lorsque le joueur possède exactement 11 points et que le Double est autorisé. |

Le niveau 3 est une stratégie heuristique simple. Il ne s'agit pas d'une stratégie optimale calculée à partir de tableaux statistiques complets.

Pour les joueurs humains, le programme affiche également une suggestion issue de la stratégie de niveau 3. Le joueur reste libre de choisir une autre action autorisée.

---

## 9. Calcul des points et cas particuliers

### 9.1 Calcul des points — `cal_points()`

Le programme commence par compter chaque As comme 11. Si le total dépasse 21, il réduit successivement la valeur d'un As de 11 à 1, ce qui revient à soustraire 10 au total.

Exemple :

```text
A + 9       = 20
A + 9 + 5   = 15   (l'As passe de 11 à 1)
A + A + 9   = 21   (un As vaut 11 et l'autre vaut 1)
```

### 9.2 Soft Hand — `is_soft()`

Une main est Soft lorsqu'elle contient au moins un As qui peut encore compter pour 11 sans dépasser 21.

Cette distinction est utilisée pour appliquer la règle H17 au croupier.

### 9.3 Blackjack naturel — `is_blackjack()`

Le Blackjack naturel est détecté par la condition :

```python
len(hand) == 2 and cal_points(hand) == 21
```

Un total de 21 obtenu avec trois cartes ou plus n'est donc pas un Blackjack naturel ; il s'agit d'un total de 21 ordinaire.

### 9.4 Bust

Un joueur ou le croupier est en Bust lorsque son total dépasse 21. Un joueur en Bust perd sa mise et ne continue pas son tour.

---

## 10. Paiement et gestion du bankroll

Le programme applique les résultats suivants :

| Résultat | Variation nette du bankroll |
|---|---:|
| Blackjack naturel gagnant | `+1,5 × mise` |
| Victoire normale | `+1 × mise` |
| Égalité | `0` |
| Défaite ou Bust | `−1 × mise` |

Dans `payout()`, les gains bruts théoriques sont comparés à la mise déjà enregistrée afin de calculer la variation nette appliquée au bankroll.

Exemple avec une mise de 10 unités :

- Blackjack gagnant : variation de `+15`, le bankroll augmente de 15.
- Victoire normale : variation de `+10`.
- Égalité : aucune variation.
- Défaite : variation de `−10`.

**Choix de gestion :** la mise est enregistrée dans `bet`, mais elle n'est pas soustraite du bankroll au moment de `betting()`. Le règlement applique directement la variation nette au bankroll. Le contrôle de la mise et du Double utilise donc le bankroll disponible avant le règlement.

---

## 11. Sauvegarde et chargement

Le programme utilise le module standard `pickle`.

- `save_game(game_info)` écrit le dictionnaire complet dans `game_info.pkl`.
- `load_game()` lit le fichier et vérifie la présence des clés principales avant de reprendre la partie.

La sauvegarde est proposée à la fin d'une manche, après l'appel à `clean()`. Le fichier contient donc l'état de la partie entre deux manches : les bankrolls, les joueurs, le sabot restant et le numéro de la prochaine manche.

Le fichier `game_info.pkl` est créé dans le répertoire courant depuis lequel le programme est lancé.

> **Précaution :** `pickle` est adapté à la sauvegarde locale de ce projet. Il ne faut pas charger un fichier pickle provenant d'une source inconnue, car le chargement d'un pickle non fiable peut exécuter du code.

---

## 12. Bibliothèques et techniques Python

### Bibliothèques

| Bibliothèque | Utilisation |
|---|---|
| `random` | Mélanger le sabot avec `random.shuffle()` et prendre des décisions aléatoires pour le robot de niveau 1. |
| `pickle` | Sauvegarder et recharger le dictionnaire `game_info`. |
| `os` | Importée dans le fichier actuel ; elle n'est pas utilisée par la logique du jeu. |

Aucune dépendance externe n'est nécessaire.

### Techniques Python mobilisées

- `random.shuffle()` : mélange la liste des cartes.
- `random.random()` : produit une valeur aléatoire pour la décision du robot de niveau 1.
- `random.randint()` : contribue au calcul de la mise automatique des robots.
- `list.append()` : ajoute une carte à une main.
- `list.pop(0)` : retire la première carte du sabot.
- `max()` et `min()` : contrôlent les limites de mise et le seuil de vérification du sabot.
- `input()` et `print()` : gèrent l'interface en console.
- `try / except` : sécurise certaines saisies et opérations de sauvegarde/chargement.
- `pickle.dump()` et `pickle.load()` : enregistrent et restaurent l'état de la partie.

---

## 13. Limites connues et évolutions possibles

Cette version constitue une base jouable et lisible, mais certaines règles ou améliorations ne sont pas couvertes :

1. **Split, Surrender et Insurance** : ces actions ne sont pas implémentées.
2. **Stratégie des robots** : les niveaux 2 et 3 utilisent des règles heuristiques simples, pas une stratégie statistiquement optimale.
3. **Sauvegarde** : elle est proposée à la fin d'une manche, et non au milieu d'un tour.
4. **Interface** : le jeu fonctionne dans le terminal ; aucune interface graphique n'est fournie.
5. **Gestion du sabot** : le sabot est reconstruit dès que son nombre de cartes passe sous 50, y compris lors de la vérification précédant un tirage.
6. **Tests automatisés** : le fichier ne contient pas encore de suite de tests unitaires.

### Pistes d'amélioration

- Ajouter des tests unitaires pour `cal_points()`, `is_soft()`, `is_blackjack()` et `payout()`.
- Séparer les règles du jeu, l'affichage et la persistance dans plusieurs fichiers Python.
- Ajouter Split, Surrender et Insurance.
- Améliorer les stratégies des robots.
- Ajouter un historique des manches et des statistiques de gains/pertes.
- Améliorer la validation des sauvegardes et la gestion des erreurs.

---

## Licence et contexte du projet

Projet pédagogique réalisé dans le cadre du cursus MIAGE APC à l'Université Toulouse 1 Capitole. Les noms des auteurs et le contexte correspondent aux documents de projet fournis.
