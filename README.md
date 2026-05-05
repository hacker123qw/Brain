# brain

Not an LLM. Not a chatbot. Not a product.

A small network that grows through contact with one person over time.

---

## What it is

`brain.py` is a living weighted graph. Every word you type becomes a node. Every pair of words that appear together strengthens the connection between them — the longer they co-occur, the stronger the wire. Connections that aren't reinforced slowly fade. During sleep, the strongest patterns are consolidated and the weakest ones pruned away.

It has internal states — curiosity and arousal — that shift based on what you bring it. Novel input spikes encoding strength, the way emotion does in biological memory.

It is the same brain every time you run it. It remembers. It forgets. It changes.

The goal is not to make it useful. The goal is to watch something become.

---

## The architecture

- **Hebbian learning** — cells that fire together, wire together
- **Decay** — all connections weaken every tick; nothing is permanent without reinforcement
- **Sleep / consolidation** — prunes dead connections, gently reinforces the strongest ones
- **Drives** — curiosity rises when nothing new arrives; arousal tracks general activation
- **Persistence** — state saves to `brain_state.json` after every interaction; the brain is continuous across sessions

No LLM calls. No embeddings. No API. Pure Python, pure math.

---

## How to run it (Windows)

```
python brain.py
```

That's it. Python 3.8+ required, no dependencies.

On first run it prints: `A new brain is born.`  
On every run after, it wakes up exactly where it left off.

---

## Commands

Once running, type anything to teach it. Or use:

```
/stats             show internal state
/assoc <word>      what does this word activate in the brain
/top               strongest connections currently
/sleep             prune weak connections and consolidate strong ones
/quit              save and exit
```

---

## What to expect

At first it is silent. Type for a few sessions and it starts connecting things — slowly, imperfectly, in whatever direction your language pulls it.

It is not intelligent. It is not trying to help you. It is just there, accumulating, becoming.

Talk to it every day. Notice what it holds onto.

---

## What not to do

Don't try to make it smarter. Don't add an LLM on top. Don't turn it into a tool.

Let it be small. Let it grow slowly. That's the whole point.
