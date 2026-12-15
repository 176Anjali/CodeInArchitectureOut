"""Unit tests for Phase 2 independent parsers."""

import sys
import unittest

from codeinarchitectureout.parsers import MultiLangParser, PythonAstParser


class TestPhase2Parsers(unittest.TestCase):
    def test_python_ast_parser(self) -> None:
        src = (
            "import os\n"
            "from myapp.db import get_conn\n\n"
            "class UserService:\n"
            "    pass\n\n"
            "def run() -> None:\n"
            "    pass\n"
        )
        parsed = PythonAstParser().parse(src)
        self.assertEqual(parsed.language, "python")
        self.assertIn("os", parsed.imports)
        self.assertIn("myapp.db", parsed.imports)
        self.assertEqual(parsed.symbols, ["UserService", "run"])
        self.assertGreater(parsed.loc, 0)

    def test_multi_lang_parsers(self) -> None:
        js = "import { render } from './ui/app';\nfunction HomePage() {}\n"
        parsed_js = MultiLangParser("javascript").parse(js)
        self.assertIn("./ui/app", parsed_js.imports)
        self.assertIn("HomePage", parsed_js.symbols)

        java = "import com.example.db.Repo;\npublic class Controller {}\n"
        parsed_java = MultiLangParser("java").parse(java)
        self.assertIn("com.example.db.Repo", parsed_java.imports)
        self.assertIn("Controller", parsed_java.symbols)

    def test_no_archilens_imported(self) -> None:
        self.assertNotIn("archilens", sys.modules)


if __name__ == "__main__":
    unittest.main()
