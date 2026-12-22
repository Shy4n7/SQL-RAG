"""Run with: python -m unittest"""
import os
import sqlite3
import tempfile
import unittest

from db_guard import Guard, check_query

ROWS = [(1, 1, "Student A", "mine", 5, "2026-01-01"), (2, 2, "Student B", "not mine", 1, "2026-01-02"), (3, 1, "Student C", "also mine", 3, "2026-01-03")]


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "t.db")
        db = sqlite3.connect(self.path)
        db.execute("CREATE TABLE trainers (id INTEGER PRIMARY KEY, name TEXT, department TEXT, attendance INTEGER)")
        db.execute("CREATE TABLE feedback (id INTEGER PRIMARY KEY, trainer_id INTEGER, student_name TEXT, feedback_text TEXT, rating INTEGER, created_at TEXT)")
        db.executemany("INSERT INTO trainers VALUES (?,?,?,?)", [(1, "One", "Java", 90), (2, "Two", "Python", 80)])
        db.executemany("INSERT INTO feedback VALUES (?,?,?,?,?,?)", ROWS)
        db.commit()
        db.close()

    def open(self, role):
        guard = Guard()
        db = sqlite3.connect(f"file:{self.path}?mode=ro", uri=True)
        self.addCleanup(db.close)
        db.set_authorizer(guard.authorize)
        for statement in guard.view_statements(role, 1 if role == "trainer" else None):
            db.execute(statement)

        def run(sql):
            with guard.locked():
                return db.execute(check_query(sql)).fetchall()

        return run

    def test_trainer_sees_only_their_rows_without_names(self):
        run = self.open("trainer")
        self.assertEqual(run("SELECT feedback_text FROM v_feedback ORDER BY id"), [("mine",), ("also mine",)])
        self.assertEqual(run("SELECT count(*) FROM temp.v_feedback"), [(2,)])
        self.assertEqual(run("SELECT name FROM v_trainers"), [("One",)])
        with self.assertRaises(sqlite3.DatabaseError):
            run("SELECT student_name FROM v_feedback")

    def test_admin_sees_everything_through_the_views(self):
        run = self.open("admin")
        self.assertEqual(len(run("SELECT student_name FROM v_feedback")), 3)
        self.assertEqual(run("SELECT t.name, avg(f.rating) FROM v_feedback f JOIN v_trainers t ON t.id = f.trainer_id GROUP BY t.id"), [("One", 4.0), ("Two", 1.0)])
        self.assertEqual(run("WITH low AS (SELECT * FROM v_feedback WHERE rating < 4) SELECT count(*) FROM low"), [(2,)])

    def test_queries_that_use_only_the_id_work(self):
        for role, count in (("trainer", 2), ("admin", 3)):
            run = self.open(role)
            self.assertEqual(len(run("SELECT id FROM v_feedback")), count)
            self.assertEqual(len(run("SELECT 1 FROM v_feedback")), count)
            self.assertEqual(run("SELECT count(id) FROM v_feedback"), [(count,)])
            self.assertEqual(len(run("SELECT id FROM v_trainers")), count - 1)

    def test_ways_around_the_views_are_refused(self):
        for role in ("trainer", "admin"):
            run = self.open(role)
            for sql in (
                "SELECT * FROM feedback",
                "SELECT * FROM MAIN.Feedback",
                "SELECT count(*) FROM feedback",
                "WITH v_feedback AS (SELECT * FROM feedback) SELECT * FROM v_feedback",
                "WITH V_Feedback AS MATERIALIZED (SELECT * FROM feedback) SELECT * FROM V_Feedback",
                "SELECT * FROM (SELECT * FROM feedback) AS v_feedback",
                "SELECT (SELECT student_name FROM feedback LIMIT 1)",
                "SELECT id FROM v_feedback UNION SELECT id FROM feedback",
                "SELECT * FROM v_feedback WHERE rating IN (SELECT rating FROM feedback)",
                "SELECT sql FROM sqlite_temp_master",
                "SELECT name FROM sqlite_master",
                "SELECT * FROM pragma_table_info('v_feedback')",
                "SELECT load_extension('x')",
                "CREATE TEMP VIEW peek AS SELECT * FROM feedback",
                "CREATE TEMP TABLE peek AS SELECT * FROM v_feedback",
                "EXPLAIN QUERY PLAN SELECT * FROM v_feedback",
                "ATTACH ':memory:' AS other",
                "PRAGMA writable_schema = 1",
                "DELETE FROM feedback",
                "WITH x AS (SELECT 1) DELETE FROM feedback",
                "DROP TABLE trainers",
                "DROP VIEW v_feedback",
                "/* SELECT */ DELETE FROM feedback",
                "SELECT 1; DELETE FROM feedback",
            ):
                with self.subTest(role=role, sql=sql), self.assertRaises((sqlite3.Error, sqlite3.Warning, ValueError)):
                    run(sql)
            self.assertTrue(run("SELECT id FROM v_feedback"))

    def test_a_new_view_is_refused_even_without_the_query_check(self):
        guard = Guard()
        db = sqlite3.connect(f"file:{self.path}?mode=ro", uri=True)
        self.addCleanup(db.close)
        db.set_authorizer(guard.authorize)
        with guard.locked(), self.assertRaises(sqlite3.DatabaseError):
            db.execute("CREATE TEMP VIEW peek AS SELECT * FROM feedback")

    def test_trainer_id_must_be_a_number(self):
        with self.assertRaises(ValueError):
            Guard().view_statements("trainer", "1 OR 1=1")


if __name__ == "__main__":
    unittest.main()
