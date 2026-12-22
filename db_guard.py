"""Keeps model-written SQL inside the views of the logged-in role.

Three layers, each one enough to stop a different kind of mistake:
1. The database file is opened read-only, so nothing can be changed.
2. Each role gets its own v_trainers and v_feedback views.
3. An authorizer checks every table a query touches while model-written SQL runs.
"""
import re
import secrets
import sqlite3
from contextlib import contextmanager

BASE_TABLES = {"trainers", "feedback"}
# SQLITE_FUNCTION and SQLITE_RECURSIVE have no name in every Python version
READ_ACTIONS = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, 31, 33}
BLOCKED_FUNCTIONS = {"load_extension"}


class Guard:
    """SQLite tells the authorizer which view a read comes from, but a WITH clause
    can use any name it likes. So the views that touch the real tables have a random
    name that a query can't guess, and v_trainers and v_feedback sit on top of them.
    """

    def __init__(self):
        key = "s" + secrets.token_hex(16)
        self._trainers, self._feedback = key + "_trainers", key + "_feedback"
        self._locked = False

    def authorize(self, action, arg1, arg2, dbname, source):
        if self._locked and action not in READ_ACTIONS:
            return sqlite3.SQLITE_DENY
        if action == 31 and (arg2 or "").lower() in BLOCKED_FUNCTIONS:
            return sqlite3.SQLITE_DENY
        if action == sqlite3.SQLITE_READ:
            table = (arg1 or "").lower()
            if table in BASE_TABLES and source not in (self._trainers, self._feedback):
                return sqlite3.SQLITE_DENY
            # the schema tables hold the random names, and pragma_ tables describe them
            if self._locked and table.startswith(("sqlite_", "pragma_", "dbstat")):
                return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    def view_statements(self, role, trainer_id=None):
        """The CREATE statements for a role. Anything but "admin" is limited to one trainer."""
        # "x IS x" is always true. It is there because SQLite forgets which view a read
        # came from when a query uses no column but the id, and would refuse the query.
        if role == "admin":
            names, only_trainer, only_feedback = "student_name, ", "", ""
        else:
            own = int(trainer_id)
            names, only_trainer, only_feedback = "", f" AND id = {own}", f" AND trainer_id = {own}"
        return [
            f"CREATE TEMP VIEW {self._trainers} AS SELECT id, name, department, attendance FROM trainers WHERE name IS name{only_trainer}",
            f"CREATE TEMP VIEW {self._feedback} AS SELECT id, trainer_id, {names}feedback_text, rating, created_at FROM feedback WHERE rating IS rating{only_feedback}",
            f"CREATE TEMP VIEW v_trainers AS SELECT * FROM {self._trainers}",
            f"CREATE TEMP VIEW v_feedback AS SELECT * FROM {self._feedback}",
        ]

    @contextmanager
    def locked(self):
        """Hold this while SQL written by the model runs."""
        self._locked = True
        try:
            yield
        finally:
            self._locked = False


def check_query(sql):
    """Only a plain query may run. EXPLAIN would print the random view names."""
    bare = re.sub(r"^(\s+|--[^\n]*(\n|$)|/\*.*?\*/)+", "", sql, flags=re.S)
    if not re.match(r"(select|with)\b", bare, re.I):
        raise ValueError("Only SELECT queries are allowed.")
    return sql
