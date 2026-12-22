import random
import pickle
import os


# ---------------------------------------------------------------------------
# CONSTANTES DU JEU
# ---------------------------------------------------------------------------

NB_DECKS = 6
MAX_PLAYERS = 5
INITIAL_BANKROLL = 100
MIN_BET = 1
CUT_CARD_THRESHOLD = 50
SAVE_FILE = "game_info.pkl"

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["A", "2", "3", "4", "5", "6", "7",
         "8", "9", "10", "J", "Q", "K"]


# ---------------------------------------------------------------------------
# 1. INITIALISATION ET GESTION DU SABOT
# ---------------------------------------------------------------------------

def build_shoe():
    """Crée et mélange un sabot composé de six jeux (312 cartes)."""
    card_lst = []

    for deck in range(NB_DECKS):
        for suit in SUITS:
            for rank in RANKS:
                card_lst.append((rank, suit))

    random.shuffle(card_lst)
    return card_lst


def ensure_shoe(game_info, min_needed=1):
    """
    Vérifie que le sabot contient suffisamment de cartes avant un tirage.
    Dans la version montrée à l'exposé, le sabot est reconstruit si son
    contenu est inférieur à max(CUT_CARD_THRESHOLD, min_needed).
    """
    if len(game_info["card_lst"]) < max(CUT_CARD_THRESHOLD, min_needed):
        print("\n[Info] Nouvelle chaussure, remélange des cartes.\n")
        game_info["card_lst"] = build_shoe()


def initial_game():
    """
    Configure une nouvelle partie :
    nombre de joueurs humains/robots, noms, niveaux et bankrolls.
    Retourne le dictionnaire game_info.
    """
    print("\n========== NOUVELLE PARTIE ==========")

    while True:
        try:
            nb_humans = int(input("Nombre de joueurs humains (0 à 5) : "))
            nb_robots = int(input("Nombre de robots (0 à 5) : "))

            if (nb_humans >= 0 and nb_robots >= 0
                    and 1 <= nb_humans + nb_robots <= MAX_PLAYERS):
                break

            print("Il faut entre 1 et 5 joueurs au total.")
        except ValueError:
            print("Veuillez saisir un nombre entier.")

    player_status = []

    for i in range(nb_humans):
        name = input(f"Nom du joueur humain {i + 1} : ").strip()
        if name == "":
            name = f"Joueur{i + 1}"

        player_status.append({
            "name": name,
            "is_player": True,
            "robot_level": 0,
            "bankroll": INITIAL_BANKROLL,
            "bet": 0,
            "player_hand": [],
            "is_blackjack": False,
            "is_bust": False
        })

    for i in range(nb_robots):
        name = f"Robot{i + 1}"

        while True:
            try:
                level = int(input(
                    f"Niveau du {name} (1 = aléatoire, 2 = simple, 3 = avancé) : "
                ))
                if 1 <= level <= 3:
                    break
                print("Le niveau doit être compris entre 1 et 3.")
            except ValueError:
                print("Veuillez saisir un nombre entier.")

        player_status.append({
            "name": name,
            "is_player": False,
            "robot_level": level,
            "bankroll": INITIAL_BANKROLL,
            "bet": 0,
            "player_hand": [],
            "is_blackjack": False,
            "is_bust": False
        })

    game_info = {
        "card_lst": build_shoe(),
        "player_status": player_status,
        "dealer_hand": [],
        "round": 1,
        "dealer_blackjack": False,
        "dealer_bust": False
    }

    return game_info


# ---------------------------------------------------------------------------
# 2. AFFICHAGE DES REGLES ET DE L'ETAT
# ---------------------------------------------------------------------------

def game_readme():
    """Affiche les règles et les commandes du jeu."""
    print("""
================ REGLES DU BLACKJACK ================
- Le jeu utilise 6 jeux de 52 cartes (312 cartes).
- Chaque joueur joue indépendamment contre le croupier.
- Les cartes 2 à 10 gardent leur valeur ; J, Q et K valent 10.
- L'As vaut 1 ou 11 selon la meilleure valeur sans dépasser 21.
- H : Hit (tirer une carte).
- S : Stand (s'arrêter).
- D : Double (doubler la mise, tirer une carte et s'arrêter).
- Le Double est disponible avec les deux cartes initiales et
  si le joueur dispose du montant nécessaire.
- Le croupier tire jusqu'à 16 et s'arrête à 17 ou plus.
- Dans cette version, le croupier tire également sur Soft 17.
- Blackjack naturel : les deux premières cartes font 21 ;
  paiement net de 1,5 fois la mise.
- Victoire normale : gain net égal à la mise.
- Egalité : mise rendue (aucun gain ni perte).
- Défaite ou Bust : perte de la mise.
- Split, Surrender et Insurance ne sont pas implémentés.
======================================================
""")


def print_state(game_info, hide_first):
    """
    Affiche le solde, la mise, les cartes et les points des joueurs.
    hide_first=True masque la deuxième carte du croupier (Hole Card).
    """
    print("\n---------------- ETAT DU JEU ----------------")

    # Joueurs
    for p in game_info["player_status"]:
        print()
        print(f'Nom du joueur : {p["name"]}', end="\t")
        print(f'Solde actuel : {p["bankroll"]}', end="\t")
        print(f'Mise de ce tour : {p["bet"]}', end="\t")
        print(f'Points actuels : {cal_points(p["player_hand"])}')

        print("Cartes du joueur :", end=" ")
        for card in p["player_hand"]:
            print(card[0] + card[1], end=", ")

        if p["is_bust"]:
            print(" Bust du joueur", end=" ")
        if p["is_blackjack"]:
            print(" Blackjack du joueur", end=" ")

        print()

    # Croupier
    if hide_first is False:
        print(
            f'Points du croupier : '
            f'{cal_points(game_info["dealer_hand"])}',
            end=" "
        )

    print("Cartes du croupier :", end=" ")
    for i in range(len(game_info["dealer_hand"])):
        if i == 1 and hide_first:
            print("??", end=" ")
        else:
            card = game_info["dealer_hand"][i]
            print(f"{card[0]}{card[1]}", end=" ")

    if game_info["dealer_bust"]:
        print(" Bust du croupier", end=" ")
    if game_info["dealer_blackjack"]:
        print(" Blackjack du croupier", end=" ")

    print("\n---------------------------------------------")


# ---------------------------------------------------------------------------
# 3. MISE ET DISTRIBUTION
# ---------------------------------------------------------------------------

def betting(game_info):
    """
    Les joueurs misent à tour de rôle.
    Humain : saisie contrôlée.
    Robot : mise automatique d'environ 5 à 10 % du solde.
    La mise n'est pas retirée immédiatement du bankroll ; le règlement
    applique ensuite le gain ou la perte nette.
    """
    for p in game_info["player_status"]:
        if p["bankroll"] < MIN_BET:
            p["bet"] = 0
            print(f'{p["name"]} ne peut plus miser.')
            continue

        if p["is_player"]:
            while True:
                bet = input(f'Mise (0-{p["bankroll"]}) : ')

                if bet.isdigit():
                    bet = int(bet)
                    if MIN_BET <= bet <= p["bankroll"]:
                        break
                    print(
                        f"La mise doit être comprise entre "
                        f"{MIN_BET} et {p['bankroll']}."
                    )
                else:
                    print("Entrée invalide, veuillez saisir un nombre.")
        else:
            # Formule visible dans la capture : bankroll // randint(10, 20)
            base = max(
                MIN_BET,
                p["bankroll"] // random.randint(10, 20)
            )
            bet = min(base, p["bankroll"])
            print(f'{p["name"]} mise automatiquement : {bet}')

        p["bet"] = bet


def dealing_all(game_info):
    """
    Distribue deux cartes à chaque joueur et au croupier.
    Deux tours de distribution : joueur(s), puis croupier.
    La deuxième carte du croupier sera masquée par print_state().
    """
    for x in range(2):
        for p in game_info["player_status"]:
            if p["bet"] > 0:
                ensure_shoe(game_info, min_needed=1)
                draw_card = game_info["card_lst"].pop(0)
                p["player_hand"].append(draw_card)

        ensure_shoe(game_info, min_needed=1)
        draw_card = game_info["card_lst"].pop(0)
        game_info["dealer_hand"].append(draw_card)

    # Détection des Blackjacks naturels après la distribution initiale.
    for p in game_info["player_status"]:
        p["is_blackjack"] = is_blackjack(p["player_hand"])
        p["is_bust"] = cal_points(p["player_hand"]) > 21

    game_info["dealer_blackjack"] = is_blackjack(
        game_info["dealer_hand"]
    )


# ---------------------------------------------------------------------------
# 4. CALCUL DES POINTS ET STRATEGIE
# ---------------------------------------------------------------------------

def cal_points(hand):
    """
    Calcule le total d'une main.
    Chaque As compte d'abord pour 11 ; si le total dépasse 21,
    sa valeur est réduite de 10 (donc de 11 à 1).
    """
    points = 0
    ace_num = 0

    for card in hand:
        rank = card[0]

        if rank == "A":
            points += 11
            ace_num += 1
        elif rank in ["J", "Q", "K"]:
            points += 10
        else:
            points += int(rank)

    while points > 21 and ace_num > 0:
        points -= 10
        ace_num -= 1

    return points


def is_soft(hand):
    """Renvoie True si la main contient un As actuellement compté pour 11."""
    points = 0
    ace_num = 0

    for card in hand:
        rank = card[0]

        if rank == "A":
            points += 11
            ace_num += 1
        elif rank in ["J", "Q", "K"]:
            points += 10
        else:
            points += int(rank)

    # Réduit les As de 11 à 1 tant que la main dépasse 21.
    while points > 21 and ace_num > 0:
        points -= 10
        ace_num -= 1

    # Il reste un As compté pour 11 : la main est soft.
    return ace_num > 0


def is_blackjack(hand):
    """Détecte un Blackjack naturel : deux cartes et un total de 21."""
    return len(hand) == 2 and cal_points(hand) == 21


def card_value(card):
    """Convertit la carte visible du croupier en valeur numérique."""
    rank = card[0]

    if rank == "A":
        return 11
    if rank in ["J", "Q", "K"]:
        return 10
    return int(rank)


def robot_command(hand, dealer_card, valid, robot_level):
    """
    Retourne l'action suggérée par le robot.
    Niveau 1 : choix aléatoire entre Hit et Stand.
    Niveau 2 : stratégie simple selon le total du joueur et la carte du croupier.
    Niveau 3 : même logique améliorée avec possibilité de Double sur 11.
    """
    sum_points_player = cal_points(hand)
    dealer_up = card_value(dealer_card)

    if robot_level == 1:
        if random.random() < 0.5:
            return "H"
        else:
            return "S"

    elif robot_level == 2:
        if sum_points_player <= 11:
            return "H"
        elif 12 <= sum_points_player <= 16:
            if dealer_up >= 6:
                return "H"
            else:
                return "S"
        else:
            return "S"

    else:
        if "D" in valid and sum_points_player == 11:
            return "D"
        elif sum_points_player <= 11:
            return "H"
        elif 12 <= sum_points_player <= 16:
            if dealer_up >= 6:
                return "H"
            else:
                return "S"
        else:
            return "S"


# ---------------------------------------------------------------------------
# 5. TOUR DES JOUEURS
# ---------------------------------------------------------------------------

def player_round(game_info):
    """
    Gère les décisions H/S/D de chaque joueur.
    Le Double est disponible uniquement avec deux cartes et un solde
    suffisant pour couvrir la mise supplémentaire.
    """
    dealer_card_vis = game_info["dealer_hand"][0]

    for p in game_info["player_status"]:
        if p["bet"] <= 0:
            continue

        # Blackjack naturel ou Bust : la main s'arrête immédiatement.
        if p["is_blackjack"] or p["is_bust"]:
            continue

        while True:
            valid = ["H", "S"]
            if p["bankroll"] >= p["bet"] and len(p["player_hand"]) == 2:
                valid.append("D")

            if p["is_player"]:
                print_state(game_info, hide_first=True)
                adv = robot_command(
                    p["player_hand"], dealer_card_vis, valid, 3
                )

                while True:
                    choice = input(
                        f'Choisissez une action {valid} '
                        f'(suggestion {adv}) : '
                    ).upper().strip()

                    if choice in valid:
                        break
                    print("Action invalide, veuillez réessayer.")
            else:
                choice = robot_command(
                    p["player_hand"],
                    dealer_card_vis,
                    valid,
                    p["robot_level"]
                )
                print(f'{p["name"]} choisit : {choice}')

            if choice == "H":
                ensure_shoe(game_info, min_needed=1)
                draw_card = game_info["card_lst"].pop(0)
                p["player_hand"].append(draw_card)

                if cal_points(p["player_hand"]) > 21:
                    p["is_bust"] = True
                    print(f'{p["name"]} : Bust !')
                    break

                # Le joueur peut continuer ; s'il atteint 21, il s'arrête.
                if cal_points(p["player_hand"]) == 21:
                    break

            elif choice == "D":
                p["bet"] *= 2
                ensure_shoe(game_info, min_needed=1)
                draw_card = game_info["card_lst"].pop(0)
                p["player_hand"].append(draw_card)

                if cal_points(p["player_hand"]) > 21:
                    p["is_bust"] = True
                break

            elif choice == "S":
                break

        p["is_bust"] = cal_points(p["player_hand"]) > 21
        p["is_blackjack"] = is_blackjack(p["player_hand"])


# ---------------------------------------------------------------------------
# 6. TOUR DU CROUPlER
# ---------------------------------------------------------------------------

def dealer_round(game_info):
    """
    Stratégie automatique du croupier :
    tirer si le total est inférieur à 17 ;
    tirer également sur Soft 17 (règle H17) ;
    s'arrêter sinon.
    """
    hand = game_info["dealer_hand"]

    points = cal_points(hand)

    # Le croupier a déjà un Blackjack naturel ou 21 : il ne tire pas.
    if is_blackjack(hand) or points >= 21:
        game_info["dealer_blackjack"] = is_blackjack(hand)
        game_info["dealer_bust"] = points > 21
        return

    while True:
        points = cal_points(hand)
        soft = is_soft(hand)

        if points < 17 or (points == 17 and soft):
            ensure_shoe(game_info, min_needed=1)
            draw_card = game_info["card_lst"].pop(0)
            hand.append(draw_card)
        else:
            break

    points = cal_points(hand)
    game_info["dealer_blackjack"] = is_blackjack(hand)
    game_info["dealer_bust"] = points > 21


# ---------------------------------------------------------------------------
# 7. RESULTATS ET PAIEMENT
# ---------------------------------------------------------------------------

def payout(game_info):
    """
    Compare chaque main au croupier et applique le paiement net :
    Blackjack naturel : +1,5 x mise ;
    victoire normale : +1 x mise ;
    égalité : 0 ;
    défaite/Bust : -1 x mise.
    """
    dealer_hand = game_info["dealer_hand"]
    dealer_points = cal_points(dealer_hand)
    dealer_blackjack = is_blackjack(dealer_hand)
    dealer_bust = dealer_points > 21

    for p in game_info["player_status"]:
        bet = p["bet"]

        if bet <= 0:
            continue

        hand = p["player_hand"]
        player_points = cal_points(hand)
        player_blackjack = is_blackjack(hand)
        outcome = 0

        if player_points > 21:
            outcome = 0
            result = -bet
            message = "perd"
        elif player_blackjack and not dealer_blackjack:
            outcome = bet * 2.5
            result = outcome - bet
            message = "gagne Blackjack"
        elif dealer_blackjack and player_blackjack:
            outcome = bet
            result = outcome - bet
            message = "égalité"
        elif dealer_blackjack:
            outcome = 0
            result = -bet
            message = "perd"
        elif dealer_bust or player_points > dealer_points:
            outcome = bet * 2
            result = outcome - bet
            message = "gagne"
        elif player_points == dealer_points:
            outcome = bet
            result = outcome - bet
            message = "égalité"
        else:
            outcome = 0
            result = -bet
            message = "perd"

        p["bankroll"] += result

        if result > 0:
            print(
                f'Joueur {p["name"]} : {message} +{result}, '
                f'solde {p["bankroll"]}'
            )
        elif result < 0:
            print(
                f'Joueur {p["name"]} : {message} {result}, '
                f'solde {p["bankroll"]}'
            )
        else:
            print(
                f'Joueur {p["name"]} : {message} {result}, '
                f'solde {p["bankroll"]}'
            )


# ---------------------------------------------------------------------------
# 8. NETTOYAGE ET SAUVEGARDE
# ---------------------------------------------------------------------------

def clean(game_info):
    """Nettoie les données temporaires à la fin de chaque manche."""
    for p in game_info["player_status"]:
        p["bet"] = 0
        p["player_hand"] = []
        p["is_blackjack"] = False
        p["is_bust"] = False

    game_info["dealer_hand"] = []
    game_info["dealer_blackjack"] = False
    game_info["dealer_bust"] = False
    game_info["round"] += 1


def save_game(game_info):
    """Sauvegarde le dictionnaire game_info avec pickle."""
    try:
        with open(SAVE_FILE, "wb") as file:
            pickle.dump(game_info, file)
        print(f"Partie sauvegardée dans {SAVE_FILE}.")
        return True
    except (OSError, pickle.PickleError) as error:
        print(f"Erreur pendant la sauvegarde : {error}")
        return False


def load_game():
    """Charge une partie sauvegardée avec pickle."""
    try:
        with open(SAVE_FILE, "rb") as file:
            game_info = pickle.load(file)

        # Contrôle minimal de la structure chargée.
        required_keys = [
            "card_lst", "player_status", "dealer_hand", "round",
            "dealer_blackjack", "dealer_bust"
        ]
        for key in required_keys:
            if key not in game_info:
                raise ValueError(f"Clé manquante dans la sauvegarde : {key}")

        print("Partie chargée avec succès.")
        return game_info

    except FileNotFoundError:
        print("Aucune sauvegarde trouvée.")
    except (OSError, pickle.PickleError, EOFError, ValueError) as error:
        print(f"Impossible de charger la partie : {error}")

    return None


# ---------------------------------------------------------------------------
# 9. BOUCLE PRINCIPALE D'UNE PARTIE
# ---------------------------------------------------------------------------

def game_start(game_info):
    """
    Boucle principale : vérification du sabot, affichage, mise, distribution,
    tours des joueurs et du croupier, règlement, nettoyage.
    En fin de manche : S = sauvegarder, C = continuer, E = quitter.
    """
    while True:
        print(f"\n========== MANCHE {game_info['round']} ==========")

        if len(game_info["card_lst"]) < CUT_CARD_THRESHOLD:
            print("\n[Info] Nouvelle chaussure, remélange des cartes.\n")
            game_info["card_lst"] = build_shoe()

        print_state(game_info, hide_first=False)
        betting(game_info)

        dealing_all(game_info)
        print_state(game_info, hide_first=True)

        player_round(game_info)

        # Révèle les cartes du croupier avant son tour.
        print("\nTour du croupier...")
        dealer_round(game_info)

        print_state(game_info, hide_first=False)
        payout(game_info)

        clean(game_info)

        while True:
            command = input(
                "\nSauvegarder (S), continuer (C) ou quitter (E) ? "
            ).upper().strip()

            if command in ["S", "C", "E"]:
                break
            print("Commande invalide.")

        if command == "S":
            save_game(game_info)
            return
        elif command == "C":
            continue
        else:
            print("Fin de la partie.")
            return


# ---------------------------------------------------------------------------
# 10. MENU PRINCIPAL
# ---------------------------------------------------------------------------

def main():
    """Menu principal : nouvelle partie, charger, règles ou quitter."""
    while True:
        print("""
=============== BLACKJACK ===============
1 - Nouvelle partie
2 - Charger une partie
3 - Lire les règles
4 - Quitter
==========================================
""")
        command = input("Choisissez une option (1-4) : ").strip()

        if command == "1":
            game_info = initial_game()
            game_start(game_info)

        elif command == "2":
            game_info = load_game()
            if game_info is not None:
                game_start(game_info)

        elif command == "3":
            game_readme()

        elif command == "4":
            print("Au revoir !")
            break

        else:
            print("Choix invalide, veuillez choisir 1, 2, 3 ou 4.")


if __name__ == "__main__":
    main()
