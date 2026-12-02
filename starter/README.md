# Personal Finance Manager

A small command-line finance manager that tracks income and expenses, keeps a running
balance, and alerts you when the balance gets low. It is built to practise four classic
design patterns: **Singleton**, **Adapter**, **Observer** and **Command** (my own choice).
It uses only the Python standard library (Python 3.8+).

## Run it

From this folder (the one containing `main.py`):

```bash
python main.py
```

Run the tests (all use the built-in `unittest`):

```bash
python -m unittest discover -v
```

PEP 8 check (a development tool only, with default settings and no exemptions): `pip install pycodestyle && pycodestyle .`

Example output of `python main.py`:

```
Adding transactions...
Transaction($100, category='TransactionCategory.INCOME') -> balance: $100.00
Transaction($50, category='TransactionCategory.EXPENSE') -> balance: $50.00
ALERT: balance $50.00 is below the $100.00 threshold!
...
Transaction($1200, category='TransactionCategory.INCOME') -> balance: $1,375.00
Net balance: $1,375.00

Undoing the last transaction...
Net balance: $175.00
```

## Project structure

```
.
├── main.py                          # wires everything together and runs the demo
├── balance/
│   ├── balance.py                   # Singleton Balance (also the Observer subject)
│   ├── balance_observer.py          # IBalanceObserver, PrintObserver, LowBalanceAlertObserver
│   └── currency.py                  # money formatting helper
├── transaction/
│   ├── transaction.py               # Transaction value object
│   ├── transaction_category.py      # INCOME / EXPENSE enum
│   ├── external_income_transaction.py  # third-party ExternalFreelanceIncome
│   └── transaction_adapter.py       # Adapter: external income -> Transaction
├── commands/
│   ├── transaction_command.py       # Command interface + ApplyTransactionCommand
│   └── transaction_manager.py       # invoker with undo / redo
└── test_*.py                        # unit tests live next to the code they test
```

```mermaid
classDiagram
    class Balance {
        <<Singleton>>
        +get_instance()$ Balance
        +apply_transaction(transaction)
        +register_observer(observer)
    }
    class IBalanceObserver {
        <<interface>>
        +update(balance, transaction)
    }
    IBalanceObserver <|-- PrintObserver
    IBalanceObserver <|-- LowBalanceAlertObserver
    Balance o-- IBalanceObserver : notifies
    class TransactionAdapter {
        +to_transaction() Transaction
    }
    TransactionAdapter ..> ExternalFreelanceIncome : adapts
    TransactionAdapter ..> Transaction : creates
    class Command {
        <<interface>>
        +execute()
        +undo()
    }
    Command <|-- ApplyTransactionCommand
    ApplyTransactionCommand --> Balance : injected
    TransactionManager --> Command : undo/redo stacks
```

## Design patterns

### 1. Singleton: `Balance`
- **Where:** `balance/balance.py`. `Balance.get_instance()` always returns the same object;
  creating a second one directly raises `RuntimeError`. A lock makes the first creation
  thread-safe.
- **Why it fits:** there is exactly one account balance, and every part of the app must
  agree on it. A second balance would silently produce wrong totals.

### 2. Adapter: `TransactionAdapter`
- **Where:** `transaction/transaction_adapter.py`.
- **Why it fits:** the freelance platform's `ExternalFreelanceIncome` (invoice ID,
  description, `typ`) is not our `Transaction`, and we do not control its code. The adapter
  converts it at the boundary, so the rest of the app only knows `Transaction`. It maps the
  external type label to a `TransactionCategory`, so it also works for other providers
  that expose `amount` and `typ`, and it raises a clear `ValueError` otherwise.

### 3. Observer: `PrintObserver` and `LowBalanceAlertObserver`
- **Where:** `balance/balance_observer.py` (observers) and `Balance.register_observer`
  (subject).
- **Why it fits:** printing and alerting are reactions to a balance change, not part of
  maintaining the balance. `Balance` just announces "this transaction changed me" and does
  not know who is listening, so new reactions (email, logging) need no change to `Balance`.
  `LowBalanceAlertObserver.alert_triggered` is true while the balance is below the
  threshold and clears when it recovers.

### 4. Command (my choice): undo and redo
- **Where:** `commands/transaction_command.py` and `commands/transaction_manager.py`.
  `ApplyTransactionCommand` turns "apply this transaction" into an object that can be
  executed and undone; `TransactionManager` keeps undo and redo stacks.
- **Why I chose it:** people make mistakes when entering transactions, and undo is the
  feature a finance tool needs most. Command also fits the existing design: the other
  three patterns do not give us a history of actions. I considered Strategy (budget plans)
  and Decorator (logging), but they add new features, whereas Command improves how
  existing operations are handled.
- **How it improves the design:**
  - *Flexibility:* actions are objects, so history, redo and future features (batching,
    scheduling) build on the same interface.
  - *Testability:* the command receives the balance as a constructor argument, so it is
    tested with a `Mock` instead of the real singleton.
  - *Scalability:* a new kind of action is one new `Command` subclass; the manager is
    unchanged.

### Dependency injection
The code was refactored so that collaborators are passed in instead of created inside:
`TransactionManager(balance)` and `ApplyTransactionCommand(balance, transaction)` receive
the balance; `PrintObserver(output=...)` and `LowBalanceAlertObserver(threshold, output=...)`
receive their output function. Tests can therefore use fakes and capture messages without
touching the console or the global singleton, and `main.py` is the only place that decides
which concrete objects are used.

## Reflection

**The four patterns and what each gave me.** Singleton guarantees one source of truth for
the balance. Adapter keeps third-party data formats out of my own code. Observer separates
"the balance changed" from "what should happen about it", which let me add printing and
low-balance alerts without touching `Balance`. Command made transactions reversible and
gave the app undo and redo.

**Trade-offs and challenges.**
- *Singleton is global state.* It is convenient, but tests share one object, so each test
  must call `reset()` and `clear_observers()`. Passing the balance into the manager and
  commands (dependency injection) limits how far the global reaches.
- *Undo is a compensating transaction.* Undoing applies the inverse transaction instead of
  restoring a snapshot, which is simple and reuses `apply_transaction`. The cost is that
  observers see the inverse (an "expense" for an undone income) rather than an "undo" event.
- *Observers run synchronously.* A slow or failing observer affects the transaction that
  triggered it. That is acceptable for a console app but would need isolation in a larger
  system.
- *Amounts are floats.* That keeps the starter's API, but money should be stored as
  `Decimal` or integer cents to avoid rounding errors; I would change this next.
- *The adapter keeps only amount and type.* Invoice IDs and project descriptions are
  dropped because `Transaction` has no place for them.
