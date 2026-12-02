import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tablerag

TABLES = {
    "people": [{"name": "ada", "team": "core"}, {"name": "grace", "team": "core"}],
    "teams": [{"team": "core", "lead": "ada"}],
}

class TableRagTests(unittest.TestCase):
    def test_join_returns_rows_and_sql(self):
        sql = "select people.name, teams.lead from people join teams on people.team = teams.team"
        result = tablerag.run_select(TABLES, sql)
        self.assertEqual(result["sql"], sql)
        self.assertEqual(result["rows"][0]["lead"], "ada")
        self.assertEqual(len(result["rows"]), 2)

    def test_insert_rejected(self):
        with self.assertRaises(ValueError):
            tablerag.run_select(TABLES, "insert into people values ('x', 'y')")

    def test_multiple_statements_rejected(self):
        with self.assertRaises(ValueError):
            tablerag.run_select(TABLES, "select name from people; select team from teams")

    def test_empty_table_rejected(self):
        with self.assertRaises(ValueError):
            tablerag.run_select({"people": []}, "select 1")

if __name__ == "__main__":
    unittest.main()
