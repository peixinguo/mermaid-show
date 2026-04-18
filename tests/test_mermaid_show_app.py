from __future__ import annotations

import unittest

from mermaid_show_app.main import WEB_DIR, build_parser, find_available_port


class MermaidShowAppTest(unittest.TestCase):
    def test_web_assets_exist(self) -> None:
        self.assertTrue((WEB_DIR / "index.html").exists())
        self.assertTrue((WEB_DIR / "app.js").exists())
        self.assertTrue((WEB_DIR / "vendor" / "mermaid.bundle.txt").exists())

    def test_parser_defaults(self) -> None:
        parser = build_parser()
        args = parser.parse_args([])
        self.assertEqual(args.host, "127.0.0.1")
        self.assertEqual(args.port, 8765)
        self.assertFalse(args.no_browser)

    def test_find_available_port_returns_positive_port(self) -> None:
        port = find_available_port("127.0.0.1", 8765)
        self.assertGreaterEqual(port, 8765)


if __name__ == "__main__":
    unittest.main()
