# Engineering rules

How code is written and changed in this repo. `CLAUDE.md` points here; read §1 before any code
change, the rest when it applies.

**How to use it.** Once you know WHAT to change, but before writing code:

1. **Clean code (§1) — always, for every change of any size.** This is the main filter. Never
   skip it because a change feels "too trivial".
2. **Principles and patterns (§2–§4) — only when they apply.** Look at them for something bigger
   than one function (a new module, endpoint or layer), and only if the change already looks
   like something familiar. Don't hunt for a pattern to justify a simple change.
   - §1 broken → fix that, pattern or not.
   - §1 fine, no pattern in sight → write the simple code as it is.
   - §1 fine and the change is already close to a pattern that really simplifies it → follow
     the pattern fully (same roles, same boundaries), not "almost like it".

The catalog chooses the SHAPE of an already-decided change. It is not permission to widen the
task, touch code outside the diff, introduce a new layer without agreement, or revive an idea
that `DECISIONS.md` has rejected.

## 1. Clean code (check first, every time)

| Rule | Meaning | Red flag |
|---|---|---|
| **Meaningful names** | A name says what it is and why, without reading the body. | `data`, `tmp2`, `flag`, `handle()`, `x` where the domain offers a real name. |
| **A function does one thing** | One level of abstraction, one reason to change. | One function validates input, computes a result and sends a notification. |
| **Shallow nesting, reads top-down** | Early `return`/`continue` instead of an `if` pyramid. | `if` inside `if` inside `for` inside `try`. |
| **Few arguments, explicit variants** | 0–3 parameters as a guide; separate variants instead of boolean switches. | `do(a, b, c, force=False, skip=False, mode=None)`. |
| **Command-query separation** | A function either does something or returns something, not both. | `get_user()` quietly creates the user if missing. |
| **Explicit error handling** | An error is an exception or an explicit result, never swallowed. | `except: pass` with no reason; returning `None`/`[]` where the caller can't tell "empty" from "broken". |
| **DRY, on the third repeat** | Extract shared code on the third literal repetition, not the second. | The same 5+ line block copied 3+ times with no shared home. |
| **No magic values** | Limits, thresholds, URLs are named constants or config with a default. | `if retries > 7:` with no clue where 7 comes from. |
| **Comments explain why** | A comment gives the reason, invariant or edge case, not a retelling. | `# increment counter` above `counter += 1`. |
| **Law of Demeter** | Talk to your direct neighbour, don't reach through others' internals. | `order.customer.address.city.name`. |
| **Fail fast** | Bad input is rejected early and clearly, not passed down to break later. | An invalid id is accepted and crashes five calls deeper with an unrelated traceback. |

## 2. OOP and SOLID

**Four pillars**

| Pillar | Meaning | Violation looks like |
|---|---|---|
| **Encapsulation** | Internal state is hidden; access goes through the public interface. | Code outside a module reaches into its private fields. |
| **Abstraction** | Only essential behaviour is exposed; details hide behind a name. | The caller must know HOW something works just to use it. |
| **Inheritance** | Specialisation for a true "is-a" relationship. | Inheriting just to reuse code where there is no is-a (use composition). |
| **Polymorphism** | Different types answer the same call in their own way. | `if type == "..."` chains where one common call point would do. |

A class is not required to apply a pillar: a module can encapsulate state, a function with a
clear contract is an abstraction, and dispatch by a dict is polymorphism without classes.

**SOLID**

| Principle | Meaning | Violation looks like |
|---|---|---|
| **S** Single responsibility | One reason to change per module or function. | One function validates, computes and emails. |
| **O** Open/closed | Add behaviour by extension, not by editing every caller. | Each new provider needs an `if/elif` edit in ten places. |
| **L** Liskov substitution | A subtype works wherever the base type does, no surprises. | An override throws or changes the contract the base kept. |
| **I** Interface segregation | Several narrow interfaces beat one wide one. | A module implements methods it doesn't need to satisfy an interface. |
| **D** Dependency inversion | High-level code depends on abstractions, not concrete details. | Business logic imports a database driver or HTTP client directly. |

**Also:** high cohesion and low coupling (the real test for "does this deserve its own file"),
composition over inheritance, KISS (the simpler of two equally extensible solutions wins) and
YAGNI (don't design for a hypothetical future requirement).

**Dependency rule.** Layers depend inward only: frameworks and drivers → adapters (HTTP handlers,
UI) → use cases (application logic) → domain. Domain code doesn't know about the web framework;
SQL doesn't leak into request handlers.

## 3. Architecture and design patterns

Reference, not a mandate. Prefer what the codebase already uses; record the chosen architecture
in `ARCHITECTURE.md` once it is decided, and treat that as higher priority than this list.

**Application level:** Layered / N-tier (the default for an app with a database), MVC, Client-Server,
Hexagonal / Clean (only if swapping external systems is a real need), Pipe-and-Filter (multi-step
data processing), CQRS and Event Sourcing (rarely justified at this size).

**Design patterns (GoF):** Factory, Builder, Singleton (in Python usually a module-level object);
Adapter, Facade, Decorator, Proxy, Composite; Strategy, Observer, State, Command, Template Method,
Chain of Responsibility.

**Backend patterns:** Repository (data access isolated from logic; no inline SQL in handlers),
Service layer (use cases called by controllers), DTO (plain data between layers), Dependency
injection (prefer the framework's mechanism over a service locator), Middleware (cross-cutting
request concerns), Gateway (one exit point per external system), Circuit breaker (stop hammering
a failing dependency).

**One owner per boundary.** Where data crosses a trust boundary (user input → handler, app →
database, app → network, error → client, untrusted HTML → page), there should be exactly one
place every crossing goes through (a repository, a gateway, middleware, a helper). New code that
crosses the boundary goes through that owner or extends it, never around it. Signs one is
missing: the same finding in several files, the same idiom hand-copied, or the same mechanism
fixed twice. Don't create one on the second similar line, only on those signs.

## 4. Working on a change

**Non-trivial changes: five steps, not two.** For anything bigger than a few lines:
1. **Analysis.** Read the actual code, not the task description: the whole target function, a
   neighbour that already solves the same kind of problem, the schema, and the callers.
2. **Rules.** Check §1 (always), the relevant parts of §2–§3, and `DECISIONS.md`.
3. **Draft.** Sketch the solution before real code: in your head for small, in text for medium,
   a separate note for large. List the forks.
4. **Rules again.** A second pass catches what the first missed.
5. **Better draft, then code.** Say what changed between drafts and which rule caused it.

**Scope.**
- No "while I'm here" changes. Related findings become a Jira issue, not part of this diff.
  Exception: database correctness or migration bugs are fixed now.
- One finding → search for the same pattern across the repo before fixing. Fixing two places
  out of six is worse than a single tracked issue covering all six.

**Refactoring.**
- Moves and renames keep behaviour exactly. Each intended behaviour change is its own commit.
- Renaming a method: search for the method name everywhere, then search again to zero leftovers.
- Removing an import: search the rest of the file for the imported name.
- A new function parameter is keyword-only, so stale positional calls fail loudly.
- Don't move a resource (connection, file, lock) inside a `try` that swallows errors: an
  infrastructure failure then looks like a normal answer.

**Verification.**
- Notes and analyses go stale: re-check against the current code before editing.
- Never claim something about a system you can't see. "I don't know" is an honest answer.
- A new test proves nothing until it has failed: break the code on purpose, watch the test go
  red, put the code back.
- A behaviour fix comes with a regression test that reproduces the exact defect against the
  real code, not a mock.
- Unit tests never touch a real database or network.

## 5. Text in code

- **Docstring** on every module, class and public function: one summary line first, then only
  the contract (what it does, invariants, known fragility). Keep it short (about 12 lines for a
  function). No history in it.
- **Comment** only for why, an invariant or an edge case, in 1–3 lines. A comment of 8+ lines is
  really a decision: put it in `DECISIONS.md` and leave a one-line reference.
- **Never in code:** commented-out code, authorship, dates, "fixed in review" notes, line numbers
  (they go stale). History lives in git and `DECISIONS.md`.
- **References:** mention an issue key only when it's needed to find a decision or spec, not as a
  signature. When a file moves, search all prose for its old name.
- **Existing text** is fixed on touch: change a function, bring its docstring and comments up to
  these rules.

## 6. Before saying "done"

1. The §1 check actually happened.
2. New tests were seen failing before passing.
3. Searches for leftovers (old names, removed imports) come back empty.
4. The affected tests pass.
5. A review pass ran for bigger changes, with real findings fixed.
6. The report says what was checked, what wasn't, and what is left.
