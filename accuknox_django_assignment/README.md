# AccuKnox Django Trainee Assignment

This is a **real Django project**, not a standalone Python script. It answers all four tasks from the assignment document.

## Requirements

- Python 3.10 or newer (Python 3.12 recommended)
- Django 5.2.x (`requirements.txt`)
- SQLite (included with Python)

## Set up in Windows PowerShell / VS Code terminal

```powershell
cd accuknox_django_assignment
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py demonstrate_all
python manage.py test
```

If activation is blocked, use `.venv\Scripts\python.exe` instead of `python` in all later commands. On macOS/Linux, activate with `source .venv/bin/activate`.

Optional web page:

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/ (the page describes the command-line demonstrations).

## Question 1: synchronous or asynchronous?

**Answer:** By default, the usual `Signal.send()` dispatch is synchronous: it waits for a synchronous receiver before returning. The project intentionally waits 0.3 seconds in `slow_receiver`; `demonstrate_all` prints `After send()` only after `Finished 0.3-second task`. The test measures elapsed time.

**Important detail:** Django also supports asynchronous receivers and `await Signal.asend()`. In newer versions, `send()` adapts async receivers, so do not incorrectly claim that signals can *never* be asynchronous. This project proves the default sync path with a sync receiver.

Key files: `demonstrations/signals.py`, `demonstrations/management/commands/demonstrate_all.py`.

## Question 2: same thread as caller?

**Answer:** Yes **for a normal synchronous receiver called by `Signal.send()`**. We obtain `threading.get_ident()` in the caller and inside the receiver and compare the IDs. They match. Do not generalize this claim to asynchronous receivers, async bridges, or custom dispatching: other configurations may run elsewhere.

Key files: `demonstrations/signals.py`, `demonstrations/management/commands/demonstrate_all.py`.

## Question 3: same database transaction?

**Answer:** When a synchronous signal receiver performs ORM operations on the same database connection while the caller is inside `transaction.atomic()`, its writes participate in that transaction. In this project, creating a `SignalRecord` fires `post_save`; the receiver creates an `AuditRecord`. We raise an exception *inside* `atomic()`, catch it *outside*, and verify that **both** insertions were rolled back.

**Crucial nuance:** Django normally uses **autocommit** by default. That means there is not automatically one long transaction shared by an entire request; the shared transaction shown here exists because the caller starts `transaction.atomic()`. `transaction.on_commit()` callbacks run after successful commit and do not behave like this immediate receiver write. Transaction sharing also depends on database alias/connection.

Key files: `demonstrations/models.py`, `demonstrations/signals.py`, `demonstrations/management/commands/demonstrate_all.py`.

## Rectangle class

`Rectangle(length: int, width: int)` implements `__iter__` using two `yield` statements. This returns values in the requested order, one dictionary at a time.

```python
rectangle = Rectangle(10, 5)
for item in rectangle:
    print(item)
# {'length': 10}
# {'width': 5}
```

Class file: `demonstrations/rectangle.py`. `__init__` enforces integer inputs.

## Suggested project walkthrough for interview

1. `settings.py` sets up the Django app and SQLite.
2. `apps.py` imports `signals.py` via `ready()` so receivers register when Django starts.
3. `signals.py` defines the two custom signals plus a `post_save` receiver.
4. `demonstrate_all.py` runs the three experiments and prints the Rectangle results.
5. `tests.py` includes automatic assertions for every question.

## Expected output (abridged)

```text
QUESTION 1
[Caller] Before send()
[Receiver] Finished 0.3-second task
[Caller] After send(); elapsed=0.30...s

QUESTION 2
[Caller] Thread ID: <number>
[Receiver] Thread ID: <same number>
[Receiver] Same thread: True

QUESTION 3
[Inside atomic] in_atomic_block=True
[Inside atomic] audit rows now=1
[Caller] Intentional rollback completed
SignalRecord rows before/after: 0/0
AuditRecord rows before/after: 0/0

RECTANGLE CLASS
{'length': 10}
{'width': 5}
```

Count values for Q3 can be different if there are already rows in the database; the **before and after values should remain equal**.

## References

- https://docs.djangoproject.com/en/5.2/topics/signals/
- https://docs.djangoproject.com/en/5.2/topics/db/transactions/

## Verification note

The files were compiled for Python syntax in the generation environment, but Django itself was not installed there due to unavailable package downloads. The Django integration tests therefore need to be run after installing dependencies locally using the commands above.
