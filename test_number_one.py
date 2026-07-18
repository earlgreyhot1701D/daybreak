"""
Unit tests for trim_inventory -- no network, no AWS, stdlib only.

Run:
    python -m pytest -q test_number_one.py
    python -m unittest test_number_one
"""

import unittest
from lambda_function import trim_inventory, DESC_CAP


# --- Hardcoded mock repos (mimics GitHub API response shape) ---------------

MOCK_REPOS = [
    {
        "name": "portfolio-site",
        "pushed_at": "2025-07-10T08:00:00Z",
        "license": {"spdx_id": "MIT", "name": "MIT License"},
        "open_issues_count": 2,
        "homepage": "https://example.com",
        "stargazers_count": 5,
        "archived": False,
        "size": 1024,
        "description": "My portfolio site with all the things",
    },
    {
        "name": "empty-repo",
        "pushed_at": "2024-01-01T00:00:00Z",
        "license": None,
        "open_issues_count": 0,
        "homepage": "",
        "stargazers_count": 0,
        "archived": True,
        "size": 0,
        "description": None,
    },
    {
        "name": "long-desc",
        "pushed_at": "2025-06-01T12:00:00Z",
        "license": {"spdx_id": None, "name": None},
        "open_issues_count": 7,
        "homepage": "https://long.example.com",
        "stargazers_count": 42,
        "archived": False,
        "size": 9999,
        "description": "A" * 500,  # well over DESC_CAP
    },
]


WHITELIST_FIELDS = {
    "name",
    "pushed_at",
    "has_license",
    "open_issues",
    "homepage",
    "stars",
    "archived",
    "size_kb",
    "description",
}


class TestTrimInventory(unittest.TestCase):
    """Property: trim_inventory maps raw GitHub objects to safe, bounded dicts."""

    def setUp(self):
        self.result = trim_inventory(MOCK_REPOS)

    # -- Whitelist fields present, nothing extra --
    def test_whitelist_fields_present(self):
        for item in self.result:
            self.assertEqual(set(item.keys()), WHITELIST_FIELDS)

    # -- Description capped at DESC_CAP --
    def test_description_capped(self):
        for item in self.result:
            self.assertLessEqual(len(item["description"]), DESC_CAP)

    def test_long_description_truncated(self):
        long_item = self.result[2]  # "long-desc" repo
        self.assertEqual(len(long_item["description"]), DESC_CAP)
        self.assertEqual(long_item["description"], "A" * DESC_CAP)

    # -- Empty homepage becomes None --
    def test_empty_homepage_is_none(self):
        empty_repo = self.result[1]  # "empty-repo"
        self.assertIsNone(empty_repo["homepage"])

    def test_present_homepage_preserved(self):
        site = self.result[0]  # "portfolio-site"
        self.assertEqual(site["homepage"], "https://example.com")

    # -- License flattened to bool --
    def test_license_is_bool(self):
        for item in self.result:
            self.assertIsInstance(item["has_license"], bool)

    def test_valid_license_true(self):
        self.assertTrue(self.result[0]["has_license"])  # MIT

    def test_no_license_false(self):
        self.assertFalse(self.result[1]["has_license"])  # None license

    def test_license_with_none_spdx_false(self):
        self.assertFalse(self.result[2]["has_license"])  # spdx_id is None

    # -- Empty input handled --
    def test_empty_input_returns_empty_list(self):
        self.assertEqual(trim_inventory([]), [])

    # -- Null description handled --
    def test_null_description_becomes_empty_string(self):
        empty_repo = self.result[1]
        self.assertEqual(empty_repo["description"], "")

    # -- Basic field mapping sanity --
    def test_field_values_mapped_correctly(self):
        site = self.result[0]
        self.assertEqual(site["name"], "portfolio-site")
        self.assertEqual(site["pushed_at"], "2025-07-10T08:00:00Z")
        self.assertEqual(site["open_issues"], 2)
        self.assertEqual(site["stars"], 5)
        self.assertFalse(site["archived"])
        self.assertEqual(site["size_kb"], 1024)


if __name__ == "__main__":
    unittest.main()
