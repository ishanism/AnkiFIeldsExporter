import unittest

from ankifieldsexporter.query_builder import build_search_query


class QueryBuilderTests(unittest.TestCase):
    def test_builds_combined_query(self):
        query = build_search_query(
            deck_name="German",
            note_type="Basic",
            selected_states=["review", "due_today"],
            custom_query="prop:ivl<5",
        )
        self.assertEqual(query, "deck:German note:Basic (is:review OR prop:due=0) prop:ivl<5")

    def test_all_states_omits_state_clause(self):
        query = build_search_query(
            deck_name="German",
            note_type=None,
            selected_states=[],
            custom_query="",
        )
        self.assertEqual(query, "deck:German")


if __name__ == "__main__":
    unittest.main()
