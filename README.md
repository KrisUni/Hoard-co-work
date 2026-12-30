# Hoard Co-work

A local canvas for working with AI agents. Arrange notes, select the context for a request, and keep the result on the board.

**Early prototype** · One text board, local demo and an experimental Codex CLI adapter. Independent of [Hoard](https://github.com/KrisUni/hoard).

## Start

Requires Python 3.11+ and a modern browser. No package installation or build step.

```sh
git clone https://github.com/KrisUni/Hoard-co-work.git
cd Hoard-co-work
python3 -m server --open
```

If you downloaded the ZIP, open a terminal in the extracted folder and run the last command. The default address is [127.0.0.1:8765](http://127.0.0.1:8765). Stop with Ctrl+C.

## Try it locally

1. Create a note with a brief. Add a second note with a constraint.
2. Shift-click the first note to select both. Drag card headers to move cards. Drag empty space to pan and scroll to zoom.
3. Enter a prompt and press **Send** or Cmd/Ctrl+Enter. **Demo** displays the prompt and selected excerpts without contacting a model.
4. Edit a note and open **Run history**. The inputs to your earlier request still show their original text.

The app stores cards, positions, prompts and input snapshots in `~/.hoard-co-work/board.sqlite3`. Removing a card leaves submitted inputs in history. Use `--data PATH` for a separate workspace. Run one server per data directory. Keep the service on loopback and use it on a trusted machine.

## Try Codex

Install and sign in to the Codex CLI separately. Check which clients are on your PATH, then enable Codex for this server session.

```sh
python3 -m server.agents
python3 -m server --codex --open
```

Select **Codex** in the composer to send a real request. This uses your local CLI account and may incur charges. The adapter submits the prompt and selected card text over stdin to a fresh Codex process in a temporary directory, requests read-only sandboxing and captures the final answer. Local CLI settings and permissions still apply. The adapter waits up to three minutes. A disconnected page does not cancel a running request. Check history before retrying.

## Scope

| Client | Current status |
| --- | --- |
| Demo | Offline preview |
| Codex | Experimental text adapter, opt-in |
| Claude Code | Executable detection only |
| Antigravity | Executable detection only |

Live streaming, cancellation, multiple boards, file attachments and cross-provider handoffs remain on the [roadmap](docs/PLAN.md). The starter uses browser JavaScript to keep setup simple. The roadmap describes the proposed later architecture.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

Tests use temporary databases, a local HTTP server and a simulated Codex subprocess. They require no account and make no paid calls.
