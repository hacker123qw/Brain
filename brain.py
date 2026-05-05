"""
brain.py — a tiny growing brain.

This is not an LLM. It does not "answer questions" intelligently.
It is a network of nodes that strengthen connections when they fire together,
forget things that aren't reinforced, and persist between sessions so it
remains the same brain over time.

Talk to it every day. Watch what grows.

Run with:  python brain.py
"""

import json
import os
import re
import time
import random
from collections import defaultdict
from datetime import datetime

# ---------- Settings you can tune ----------
BRAIN_FILE = "brain_state.json"
LEARNING_RATE = 0.15      # how much a connection strengthens per co-firing
DECAY_RATE = 0.999        # multiplier applied to all weights every tick (forgetting)
ACTIVATION_THRESHOLD = 0.05   # connections weaker than this don't propagate
PRUNE_THRESHOLD = 0.01    # connections weaker than this get deleted during sleep
NOVELTY_BOOST = 2.0       # new concepts encode more strongly (like emotion does)
SPREAD_DEPTH = 2          # how far activation spreads through the network


# ---------- The brain itself ----------
class Brain:
    def __init__(self):
        # Every node is a concept (a word, for now). It has:
        #   - times_seen: how often it's appeared
        #   - first_seen / last_seen: when
        # Connections are stored as: connections[a][b] = weight
        self.nodes = {}
        self.connections = defaultdict(lambda: defaultdict(float))
        self.drives = {
            "curiosity": 0.5,   # rises when nothing new comes in, falls when fed
            "arousal": 0.3,     # general activation level
        }
        self.session_count = 0
        self.total_interactions = 0
        self.born_at = datetime.now().isoformat()

    # -------- Memory: the heart of it --------
    def encode(self, tokens):
        """Take a list of tokens and weave them into the network."""
        if not tokens:
            return

        novel_tokens = [t for t in tokens if t not in self.nodes]
        novelty_ratio = len(novel_tokens) / max(len(tokens), 1)

        # Curiosity rises with novelty, falls otherwise
        self.drives["curiosity"] = max(0.0, min(1.0,
            self.drives["curiosity"] * 0.9 + novelty_ratio * 0.5))
        self.drives["arousal"] = max(0.0, min(1.0,
            self.drives["arousal"] * 0.95 + 0.3))

        # Boost based on novelty — new things encode harder, like emotion does
        emotional_weight = 1.0 + (novelty_ratio * NOVELTY_BOOST)

        now = time.time()
        for tok in tokens:
            if tok not in self.nodes:
                self.nodes[tok] = {
                    "times_seen": 0,
                    "first_seen": now,
                    "last_seen": now,
                }
            self.nodes[tok]["times_seen"] += 1
            self.nodes[tok]["last_seen"] = now

        # Hebbian rule: cells that fire together, wire together.
        # Every pair of tokens in this input strengthens its mutual connection.
        for i, a in enumerate(tokens):
            for b in tokens[i+1:]:
                if a == b:
                    continue
                delta = LEARNING_RATE * emotional_weight
                self.connections[a][b] = min(1.0, self.connections[a][b] + delta)
                self.connections[b][a] = min(1.0, self.connections[b][a] + delta)

        self.total_interactions += 1

    def activate(self, seed_tokens, depth=SPREAD_DEPTH):
        """Spread activation from seed tokens through the network.
        Returns a dict {token: activation_level} of what lit up."""
        activation = defaultdict(float)
        for t in seed_tokens:
            if t in self.nodes:
                activation[t] = 1.0

        frontier = list(seed_tokens)
        for _ in range(depth):
            next_frontier = []
            for node in frontier:
                if node not in self.connections:
                    continue
                for neighbor, weight in self.connections[node].items():
                    if weight < ACTIVATION_THRESHOLD:
                        continue
                    propagated = activation[node] * weight * 0.5
                    if propagated > activation[neighbor]:
                        activation[neighbor] = propagated
                        next_frontier.append(neighbor)
            frontier = next_frontier
        # Don't return the seeds themselves
        for t in seed_tokens:
            activation.pop(t, None)
        return activation

    def decay(self):
        """Forgetting. Every tick, all connections weaken slightly."""
        for a in list(self.connections.keys()):
            for b in list(self.connections[a].keys()):
                self.connections[a][b] *= DECAY_RATE

    # -------- Sleep: consolidation --------
    def sleep(self):
        """Run during downtime. Prunes dead connections, replays strong patterns."""
        pruned = 0
        for a in list(self.connections.keys()):
            for b in list(self.connections[a].keys()):
                if self.connections[a][b] < PRUNE_THRESHOLD:
                    del self.connections[a][b]
                    pruned += 1
            if not self.connections[a]:
                del self.connections[a]

        # Replay: take the strongest connections and slightly reinforce them.
        # This mimics how sleep consolidates important memories.
        all_pairs = []
        for a, neighbors in self.connections.items():
            for b, w in neighbors.items():
                all_pairs.append((w, a, b))
        all_pairs.sort(reverse=True)
        for w, a, b in all_pairs[:50]:
            self.connections[a][b] = min(1.0, self.connections[a][b] * 1.05)

        return pruned

    # -------- Persistence: the same brain over time --------
    def save(self, path=BRAIN_FILE):
        data = {
            "nodes": self.nodes,
            "connections": {a: dict(neighbors) for a, neighbors in self.connections.items()},
            "drives": self.drives,
            "session_count": self.session_count,
            "total_interactions": self.total_interactions,
            "born_at": self.born_at,
        }
        with open(path, "w") as f:
            json.dump(data, f)

    def load(self, path=BRAIN_FILE):
        if not os.path.exists(path):
            return False
        with open(path, "r") as f:
            data = json.load(f)
        self.nodes = data["nodes"]
        self.connections = defaultdict(lambda: defaultdict(float))
        for a, neighbors in data["connections"].items():
            for b, w in neighbors.items():
                self.connections[a][b] = w
        self.drives = data.get("drives", self.drives)
        self.session_count = data.get("session_count", 0)
        self.total_interactions = data.get("total_interactions", 0)
        self.born_at = data.get("born_at", self.born_at)
        return True

    # -------- Introspection: see what's happening inside --------
    def stats(self):
        total_connections = sum(len(n) for n in self.connections.values()) // 2
        return {
            "nodes": len(self.nodes),
            "connections": total_connections,
            "interactions": self.total_interactions,
            "sessions": self.session_count,
            "curiosity": round(self.drives["curiosity"], 2),
            "arousal": round(self.drives["arousal"], 2),
            "born_at": self.born_at,
        }

    def strongest_connections(self, n=10):
        pairs = []
        seen = set()
        for a, neighbors in self.connections.items():
            for b, w in neighbors.items():
                key = tuple(sorted([a, b]))
                if key in seen:
                    continue
                seen.add(key)
                pairs.append((w, a, b))
        pairs.sort(reverse=True)
        return pairs[:n]

    def associations(self, word, n=5):
        """What does this word make the brain think of?"""
        activated = self.activate([word.lower()])
        ranked = sorted(activated.items(), key=lambda x: -x[1])
        return ranked[:n]


# ---------- Talking to it ----------
def tokenize(text):
    """Very simple: lowercase, split on non-letters, drop short common words."""
    stopwords = {"the", "a", "an", "is", "are", "was", "were", "be", "to", "of",
                 "in", "on", "at", "for", "and", "or", "but", "i", "you", "it",
                 "this", "that", "with", "as", "by", "from", "have", "has", "had",
                 "do", "does", "did", "so", "if", "then", "than", "what", "when",
                 "where", "how", "why", "who"}
    tokens = re.findall(r"[a-zA-Z]+", text.lower())
    return [t for t in tokens if len(t) > 2 and t not in stopwords]


def main():
    brain = Brain()
    loaded = brain.load()

    print("=" * 60)
    if loaded:
        s = brain.stats()
        print(f"Brain awakens.")
        print(f"  Born:        {s['born_at']}")
        print(f"  Sessions:    {s['sessions']}")
        print(f"  Concepts:    {s['nodes']}")
        print(f"  Connections: {s['connections']}")
        print(f"  Curiosity:   {s['curiosity']}    Arousal: {s['arousal']}")
    else:
        print("A new brain is born.")
    print("=" * 60)
    print("Type anything to teach it. Special commands:")
    print("  /stats             -- show what's inside")
    print("  /assoc <word>      -- what does it associate with this word")
    print("  /top               -- strongest connections it has formed")
    print("  /sleep             -- consolidate (prune and reinforce)")
    print("  /quit              -- save and exit")
    print()

    brain.session_count += 1

    while True:
        try:
            user = input("you > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not user:
            continue

        if user.startswith("/"):
            parts = user.split(maxsplit=1)
            cmd = parts[0]
            arg = parts[1] if len(parts) > 1 else ""

            if cmd == "/quit":
                break
            elif cmd == "/stats":
                for k, v in brain.stats().items():
                    print(f"  {k}: {v}")
            elif cmd == "/assoc":
                if not arg:
                    print("  usage: /assoc <word>")
                    continue
                results = brain.associations(arg.strip())
                if not results:
                    print(f"  '{arg}' has no associations yet.")
                else:
                    print(f"  '{arg}' makes the brain think of:")
                    for word, level in results:
                        print(f"    {word}  ({level:.3f})")
            elif cmd == "/top":
                pairs = brain.strongest_connections()
                if not pairs:
                    print("  no connections yet.")
                else:
                    print("  strongest connections:")
                    for w, a, b in pairs:
                        print(f"    {a} <-> {b}   ({w:.3f})")
            elif cmd == "/sleep":
                pruned = brain.sleep()
                print(f"  slept. pruned {pruned} weak connections.")
            else:
                print("  unknown command.")
            continue

        tokens = tokenize(user)
        brain.encode(tokens)
        brain.decay()

        # The brain "responds" by showing what your input activated in it.
        # This isn't language generation — it's the brain showing you what
        # your words pulled up from inside it.
        activated = brain.activate(tokens)
        if activated:
            top = sorted(activated.items(), key=lambda x: -x[1])[:5]
            echo = ", ".join(f"{w}" for w, _ in top)
            print(f"brain ~ stirred: {echo}")
        else:
            print(f"brain ~ (quiet — nothing yet connects to this)")

        # Save every interaction. We never want to lose anything.
        brain.save()

    brain.save()
    print("\nBrain sleeps. State saved.")


if __name__ == "__main__":
    main()
