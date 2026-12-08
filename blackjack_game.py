#!/usr/bin/env python3
"""Blackjack — classic 21 card game against the dealer (terminal edition).

Features: full 52-card deck, ace handling (1 or 11), hit/stand/double,
dealer draws to 17, chip balance that persists across rounds.
Run:  python3 blackjack_game.py
"""
import argparse
import random
import sys

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
VALUES = {"A": 11, "J": 10, "Q": 10, "K": 10}


def new_deck():
    deck = [(rank, suit) for suit in SUITS for rank in RANKS]
    random.shuffle(deck)
    return deck


def hand_value(hand):
    total = sum(VALUES.get(r, int(r)) for r, _ in hand)
    aces = sum(1 for r, _ in hand if r == "A")
    while total > 21 and aces:
        total -= 10
        aces -= 1
    return total


def show(hand, label, hide_first=False):
    cards = ["??"] + [f"{r}{s}" for r, s in hand[1:]] if hide_first else [f"{r}{s}" for r, s in hand]
    value = "?" if hide_first else str(hand_value(hand))
    print(f"{label}: {' '.join(cards)}  (value: {value})")


def ask(prompt):
    try:
        return input(prompt).strip().lower()
    except (EOFError, KeyboardInterrupt):
        print("\nThanks for playing!")
        sys.exit(0)


def play_round(deck, chips):
    bet = 0
    while True:
        raw = ask(f"\nYou have {chips} chips. Place your bet (or 'q' to quit): ")
        if raw in ("q", "quit"):
            return chips, False
        try:
            bet = int(raw)
        except ValueError:
            print("Enter a whole number.")
            continue
        if bet <= 0:
            print("Bet must be positive.")
        elif bet > chips:
            print("You don't have that many chips.")
        else:
            break
    player = [deck.pop(), deck.pop()]
    dealer = [deck.pop(), deck.pop()]
    doubled = False
    while True:
        print()
        show(dealer, "Dealer", hide_first=True)
        show(player, "You")
        if hand_value(player) == 21:
            print("Blackjack! 🎉")
            break
        move = ask("Hit (h), Stand (s)" + (", Double (d)" if len(player) == 2 and chips >= bet * 2 else "") + ": ")
        if move == "h":
            player.append(deck.pop())
            if hand_value(player) > 21:
                show(player, "You")
                print("Bust! You lose.")
                return chips - bet, True
        elif move == "d" and len(player) == 2 and chips >= bet * 2:
            bet *= 2
            doubled = True
            player.append(deck.pop())
            print(f"Doubled down to {bet} chips.")
            show(player, "You")
            if hand_value(player) > 21:
                print("Bust! You lose.")
                return chips - bet, True
            break
        elif move == "s":
            break
        else:
            print("Type h, s" + (" or d" if len(player) == 2 else "") + ".")
    print()
    show(dealer, "Dealer")
    while hand_value(dealer) < 17:
        dealer.append(deck.pop())
        show(dealer, "Dealer")
    pv, dv = hand_value(player), hand_value(dealer)
    if dv > 21:
        print(f"Dealer busts! You win {bet} chips.")
        return chips + bet, True
    if pv > dv:
        print(f"You win {bet} chips! ({pv} vs {dv})")
        return chips + bet, True
    if pv < dv:
        print(f"Dealer wins. ({dv} vs {pv})")
        return chips - bet, True
    print("Push — bet returned.")
    return chips, True


def main():
    parser = argparse.ArgumentParser(description="Blackjack — beat the dealer to 21 without busting.")
    parser.add_argument("--chips", type=int, default=100, help="Starting chips (default: 100)")
    args = parser.parse_args()
    chips = args.chips
    print("=== BLACKJACK ===")
    print("Beat the dealer to 21 without going over. Dealer stands on 17.")
    while chips > 0:
        deck = new_deck()
        chips, again = play_round(deck, chips)
        if not again:
            break
        if chips <= 0:
            print("\nYou're out of chips! Game over.")
            break
        if ask("Play another round? (y/n): ") not in ("y", "yes", ""):
            break
    print(f"\nYou leave with {chips} chips. Thanks for playing!")


if __name__ == "__main__":
    main()
