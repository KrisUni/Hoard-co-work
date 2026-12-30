# A shared canvas for Codex, Claude Code and Antigravity

**Implementation plan for a new repository · 30 December 2026**
Repository **Hoard Co-work**. Independent of Hoard. Local-first, single-user, initially for Linux and macOS.

## 1. The product decision

Open a board, select some work, and tell an agent what to do. The result appears beside the inputs. You can edit it, compare alternatives, or give it to a different agent without reconstructing the conversation.

The first audience is someone already switching between AI tools to get one project done. The first problem to solve is the effort of explaining the same work again. **The project should still make sense after every provider session has expired.**

Start with a blank canvas and a prompt. A one-off question should take about as much effort as asking it in a terminal. Give people structure when they have several things to compare or decisions worth keeping.

### The first demo worth recording

Use Hoard's Proposals tab as the subject of the work. Run the new app independently.

1. Paste a screenshot of the tab and a note saying “Keep the dark theme. Make the active version obvious.” Leave an unrelated reference beside them.
2. Select the screenshot and note. Ask Claude Code for two approaches. Turn each useful part of its answer into a card by selecting text and choosing **Keep on board**.
3. Edit one suggestion yourself. Select that revision and the screenshot. Ask Codex to produce a self-contained HTML mockup. Inspect the preview and pin “This hides the current choice” to the image of the result.
4. Choose **Try another**. Keep both versions visible. Select both previews and the original note. Ask Antigravity which version meets the brief and why.
5. Pick one, record the reason, then close the app. Reopen it and show the inputs, the human edit, both alternatives and the decision. Continue from the pick with a fresh agent.

The demo passes when nobody pastes an earlier chat into a later one, the unrelated reference stays out of the app's outgoing request, and the original Hoard checkout remains untouched. If an adapter cannot accept images, show that before sending and mark the image test incomplete.

## 2. What the interface should feel like

| Surface | Normal state | When needed |
| --- | --- | --- |
| Home | Recent projects, New project | Search and reopen |
| Canvas | Dark background, editable cards, free placement | Drag to select, paste files, zoom to a group, collapse alternatives |
| Composer | Prompt, agent choice, Send | Selected input chips, session mode, permissions, Cancel |
| Result | A useful answer or preview with its author | Follow up, edit a copy, branch, compare, pick |
| Side panel | Closed | Exact inputs, thread, activity, errors and revision history |

Keep Hoard's trackpad feel, restrained controls and direct manipulation. New results appear beside their source without moving the camera while someone is working. Reveal ancestry on selection. A board full of permanent arrows will be difficult to read.

**Conversation stays attached to the work.** A follow-up lives in the result's thread. It can update the result through a new revision. A deliberate branch makes a sibling card. Keep process messages and tool output in the activity panel. Let users promote any useful answer to the board. Do not make a card for every turn.

**Direct action is the default.** Sending a prompt launches the selected agent once. With nothing selected, the user can ask a question immediately. With cards selected, show their titles and revisions above the prompt. No setup wizard, workflow diagram or mandatory review step.

### Rules that remove ambiguity

| User action | App behaviour |
| --- | --- |
| Move a card or draw an arrow | Change layout or add a visual relationship. Never change an existing request. |
| Select three cards | Include their visible revisions. Nearby cards, ancestors and connected groups stay out unless added. |
| Pin a project instruction | Show it as a removable input on every new request. |
| Ask for an alternative | Branch from the displayed inputs. Show which earlier answer, if any, is included. |
| Combine two versions | Send both exact versions and the user's instructions. Save a new result with two parents. |
| Choose a version | Record the revision and optional rationale. Changing the pick leaves prior work intact. |
| Apply a change | Use a separate, explicit action against a named destination with a visible diff. |

## 3. What to take from Hoard

Start with an empty repository and a new data format. Hoard 2.35 is a reference implementation and a real project to test against. Keep its existing game workflows usable throughout.

| Reference in [KrisUni/hoard](https://github.com/KrisUni/hoard) | Carry forward | Leave behind |
| --- | --- | --- |
| [Proposal UI](https://github.com/KrisUni/hoard/blob/HEAD/web/proposals.js) and [media](https://github.com/KrisUni/hoard/blob/HEAD/web/proposal-media.js) | Pointer zoom, placement, pins, comparison, feedback batches | Global page state and game-specific trial controls |
| [Proposal state](https://github.com/KrisUni/hoard/blob/HEAD/proposal_canvas.py) | Exact parent revisions, alternatives and human choices | Prop movement, trial lifecycle, legacy migration |
| [Delivery](https://github.com/KrisUni/hoard/blob/HEAD/proposal_delivery.py) | Per-result routing, interrupted delivery handling, public progress | Provider-specific desktop wake-up logic in the core |
| [Production](https://github.com/KrisUni/hoard/blob/HEAD/production.py) and [workspace](https://github.com/KrisUni/hoard/blob/HEAD/workspace.py) | Durable runs, retained drafts, conflict checks | Phase logic and asset registry assumptions |
| [Connections](https://github.com/KrisUni/hoard/blob/HEAD/connections.py) and [server](https://github.com/KrisUni/hoard/blob/HEAD/server.py) | Local startup, provider discovery, private connection data | Imports that pull Blender, Unreal or gate control into startup |

Port a small function only when its dependencies fit the new design. Give it a regression test and record the source commit. Preserve the [MIT notice](https://github.com/KrisUni/hoard/blob/HEAD/LICENSE) for reused portions. No shared database, runtime dependency, submodule or simultaneous rewrite of Hoard.

## 4. Implementation sequence

Each row ends in a demonstration. Keep the product runnable after every merge. The order prioritises the most uncertain integration work and an early point where the project can be judged.

| Release | Build | Exit test |
| --- | --- | --- |
| **0.0 · Provider check** | Run one tiny text task through each installed CLI. Record versions, login state, event formats, final answer, cancellation and permission behaviour. Add a deterministic fake provider. | Publish a capability table backed by local tests. A missing CLI shows a specific setup instruction. No account needed for automated tests. |
| **0.1 · One useful board** | Python server, SQLite, browser canvas, text cards, selection, composer, Codex, progress and stop. Save before launch. | Select two notes, send once, get a linked answer, reopen and inspect the exact inputs. Change board during the run and verify the answer lands on the original board. |
| **0.2 · Switch agents** | Claude Code and Antigravity adapters, fresh handoffs, editable result revisions, follow-up threads, request preview. | Codex drafts, Claude revises a human edit, Antigravity checks the result. Repeat in reverse. No manual transcript transfer or silent provider substitution. |
| **0.3 · Compare and decide** | Branch, side-by-side comparison, combine, choose, undo choice, show ancestry. Add collapsed groups and keyboard navigation. | Compare two independent drafts from identical inputs. Combine parts, choose a result and retrieve the original after a restart. |
| **0.4 · Visual work** | Paste screenshots, attach files, preview Markdown, images, text diffs and isolated HTML. Add revision-specific pins and batched feedback. | Record the full Proposals demo in section 1. A pin on version A never moves to version B automatically. |
| **0.5 · Real project changes** | Attach a Git project, generate changes in a disposable checkout, inspect a patch, run checks and explicitly apply to a new local branch. | Two alternatives can change the same file independently. Applying one preserves existing user edits. A moved base blocks a stale apply. |
| **1.0 · Daily use** | Recovery, export and restore, search, setup, accessibility, large-board performance and two weeks of real use. | Meet the release criteria in section 8 on Linux and macOS. Document any provider-specific gaps. |

**First decision point at 0.2.** Run the same small task in existing tools and in the board. If switching still requires explaining the work again, improve what a card carries forward before adding comparison controls or more media formats.

### First five pull requests

1. **Bootstrap and measure.** Add a one-command local start, a temporary workspace fixture, a mock adapter and a manually invoked provider probe. Save scrubbed sample events. Never run billable probes on startup or in ordinary CI.
2. **Persist a board.** Create notes, edit a revision, drag cards and reload. Test separate content and layout updates. Include one migration test from the initial schema.
3. **Send a frozen selection.** Implement the composer and a single submission transaction. A fake provider should show progress and return a linked answer. Test double-clicks, switching boards, concurrent edits and page refresh.
4. **Run Codex.** Stream public events, capture the final answer, cancel a real process and recover interrupted state. Show setup errors in the composer. This completes 0.1.
5. **Prove the handoff.** Add Claude Code using the same contract. Send an edited Codex result to a fresh Claude session. Verify the exact submitted text in a fixture. Add Antigravity next and run the complete 0.2 matrix.

## 5. Repository and data design

**Proposed stack.** Python 3.11+ for the local service and process management, SQLite for metadata, ordinary files for content, TypeScript and Vite for the browser. Start with DOM cards and CSS transforms so text editing and selection are native. Use HTTP for commands and server-sent events for progress. Keep one local process and one web client. Defer a desktop wrapper.

| Directory | Owns |
| --- | --- |
| `server/core/` | Boards, revisions, context selection, runs and decisions |
| `server/adapters/` | Fake, Codex, Claude Code and Antigravity integrations |
| `server/storage/` | Transactions, migrations, blobs, backup and restore |
| `server/http/` | Local routes, request validation, activity stream |
| `web/src/` | Canvas, composer, review, activity and file previews |
| `tests/` | Adapter fixtures, integration tests and browser journeys |
| `docs/` | Startup, capability matrix, design decisions and benchmark results |

Create directories when the first code needs them. Keep one repository and avoid a plugin framework until a second real implementation needs it.

### Smallest durable model

| Record | Purpose |
| --- | --- |
| Project / Board | A private working collection and one or more views of its work |
| Card / Revision | Stable identity and immutable content. A revision points to text or a file hash, author and previous revision. |
| Placement | Board, card, position, size and grouping. Camera and selection stay local to the view. |
| Run / Input / Output | One request, its ordered revision IDs, provider, mode, permissions, events and returned revisions |
| Decision | Picked revision, alternatives, reason and any superseded decision |
| Annotation | Target revision, location or text range and feedback. Add with visual review. |

A conversation is a sequence of related runs. A comparison is a view over revisions. A branch is a new output from existing inputs. Start with these relationships before adding more database concepts. Store original imported bytes by content hash so repeated use does not duplicate large files.

### How Send works

1. Capture the board ID, displayed revision IDs, explicit pins, prompt, provider and unique request ID at the click. Flush any pending edits to those cards. Reject a conflict visibly.
2. In one transaction, validate the inputs, persist the exact request and enqueue it once. A repeated request ID returns the existing run. Never re-read the globally active board to construct a job.
3. Assemble the selected content into a per-run directory. Preserve the submitted prompt, file list, hashes and source IDs. Show unsupported inputs before launch. Treat file contents as reference material.
4. Stream public events with sequence numbers. Refresh reconnects to the existing run. Persist final outputs against the original board and inputs, even if the user later edits them.
5. A new pick can mark dependent work as based on an older choice. Do not rerun or rewrite descendants automatically.

A successful process exit alone does not prove that the expected file exists. Validate the returned result. Distinguish an answer, a draft change, a passed check and an applied change in the UI.

## 6. One interface, three adapters

Start with installed CLIs and their existing sign-in flows. Keep account setup with the provider. Direct launch from the canvas is the first integration. A later MCP bridge can let agents in external chats inspect explicitly shared cards and return results to the same board.

| Adapter | Documented starting point | Verify on each supported installation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/noninteractive/) | `codex exec --json` | Fresh run outside a project, exact thread resume, file access, cancellation |
| [Claude Code](https://code.claude.com/docs/en/headless) | `claude -p --output-format stream-json --verbose` | Session ID, loaded project instructions, permission prompts, final event |
| [Antigravity](https://antigravity.google/docs/cli/headless/) | `agy -p` with `--output-format stream-json` | Installed flags, files and images, conversation identity, denied tool behaviour |

These are integration leads from provider documentation. No local compatibility results are assumed. Test text, images, returned files, streaming, session resume, cancellation and write restrictions separately. Show a capability as available only after the installed version passes its check. Keep the others usable when one fails.

**Adapter contract.** Each adapter reports capabilities, starts a request, yields public events and can request cancellation. Map native events to started, progress, needs input, output, completed, failed and cancelled. Keep raw credentials and private session handles out of cards, exports and logs. Record duration and reported usage where available. Missing usage stays unknown.

**Session policy.** Start fresh on provider changes, branches and independent reviews. For an ordinary follow-up, offer continuation of the exact linked session when supported. Label it visibly because previous context may influence the answer. Never resume the latest session by guesswork. If a session is gone, offer a fresh run from the saved inputs and result. Show any missing files first.

**Recovery.** Persist queued, running, waiting, cancelling and terminal states. If a launch might have reached a provider before a crash, mark its status unknown. Reconcile when possible, otherwise let the user retry explicitly. A second paid call must never be the automatic recovery strategy. Say whether cancellation was confirmed and retain partial outputs separately.

## 7. Protect the project while keeping the interaction simple

- **Default scope.** The app sends only the visible selection and named instructions. A provider may independently load local configuration or use its permitted tools. Display effective access separately from the input list. Do not promise isolation based on prompt wording or a working directory.
- **Local service.** Bind to loopback, validate origins and require a per-launch token for mutations. Keep the database and provider routing outside project checkouts. Launch executables with argument arrays. Accept only expected files under the run directory and reject path escapes.
- **Previews.** Render untrusted text safely. Use an isolated, network-disabled, script-disabled preview for static HTML. Do not execute arbitrary returned code to display a card.
- **Real code.** At 0.5, start from an explicit committed base. Explain when uncommitted changes are excluded. Use a disposable checkout per branch and enforce process permissions separately. If write confinement cannot be verified, offer a proposed diff only. Test commands require an explicitly configured or approved environment.
- **Apply.** Show the target branch, base, full diff and test result. Recheck the base before applying. Create a new local branch with the reviewed change, verify its tree, and report its commit. Leave the user's working tree alone. Keep merge and push manual. Undoing a board choice never claims to undo an external change.

## 8. Decide whether this is better than using the agents directly

Use a two-week trial. Compare similar tasks with the same agents and inputs. Alternate which workflow goes first. Log hands-on minutes separately from provider wait time, manual context transfers, corrections caused by the wrong version, and whether the result was usable. Collect usage or cost only when available.

| Trial | What it reveals |
| --- | --- |
| Redesign a Hoard control from screenshots | Can someone compare alternatives, annotate and recover a decision? |
| Fix a small bug in a disposable copy of Hoard | Can a second agent review the exact patch while the original checkout stays clean? |
| Turn research notes into a short argument and critique | Can a non-code task work without a repo, game vocabulary or predefined stages? |

**Proposed release criteria**

- Complete all three tasks with no manual transcript transfer. Reopen each project the following day and find the chosen version, its reason and its inputs within 30 seconds.
- Across at least six matched pairs, reduce median hands-on time by 20% without reducing the number of usable results. Treat this as a personal product decision, not a population study.
- Pass automated tests for duplicate submission, wrong-board delivery, stale edits, session loss, interrupted launch, cancelled work, conflicting apply and export/restore. Zero silent lost revisions, unintended writes or duplicate launches.
- Check keyboard navigation, trackpad pan and pointer-centred zoom with 200 mixed cards. Opening a large board should not load every full-size file.
- Run a real text handoff on all three providers. Document tested OS and CLI versions and visibly disable unsupported operations. Verify the app remains useful with a single installed provider.

## 9. Direction after 1.0

Follow repeated work. If the same sequence keeps appearing, support saving a selected group as a reusable template. If users frequently move between the canvas and existing chats, prioritise a small MCP bridge. If they repeatedly ask for specialist previews, extract a renderer interface and try Hoard's 3D viewer as the first demanding example.

Defer automatic multi-agent scheduling, a workflow language, global semantic memory, multiplayer, cloud sync, marketplaces and a universal file editor. None is needed to validate the first claim.

**The first public demo should show one piece of work moving through three agents, a human edit and a final choice in less than two minutes of edited footage.** The viewer should be able to point at the result and explain how it came to exist.
