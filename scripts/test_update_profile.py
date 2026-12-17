#!/usr/bin/env python3
import base64
import os
import sys
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import update_profile


class ProfileGeneratorTests(unittest.TestCase):
    def make_repo(self, name, language="Python", description="A test repository.", **extra):
        repo = {
            "name": name,
            "html_url": f"https://github.com/3spress0/{name}",
            "language": language,
            "updated_at": "2026-12-17T08:00:00Z",
            "description": description,
            "stargazers_count": 2,
            "fork": False,
            "archived": False,
            "private": False,
        }
        repo.update(extra)
        return repo

    def test_profile_repository_is_excluded(self):
        svg = update_profile.render_svg([
            self.make_repo("3spress0", language="SVG"),
            self.make_repo("demo"),
        ])
        self.assertNotIn('href="https://github.com/3spress0/3spress0"', svg)
        self.assertIn('href="https://github.com/3spress0/demo"', svg)

    def test_all_other_public_repositories_are_kept(self):
        svg = update_profile.render_svg([
            self.make_repo("first"),
            self.make_repo("second", fork=True),
            self.make_repo("third", archived=True),
        ])
        self.assertIn('href="https://github.com/3spress0/first"', svg)
        self.assertIn('href="https://github.com/3spress0/second"', svg)
        self.assertIn('href="https://github.com/3spress0/third"', svg)

    def test_language_summary_is_derived_from_repository_data(self):
        svg = update_profile.render_svg([
            self.make_repo("one", language="Python"),
            self.make_repo("two", language="JavaScript"),
            self.make_repo("three", language="JavaScript"),
        ])
        self.assertIn("JavaScript  /  Python", svg)
        self.assertNotIn("C++", svg)

    def test_long_names_are_truncated_but_preserved_in_title(self):
        name = "repository-" + "x" * 60
        svg = update_profile.render_svg([self.make_repo(name)])
        self.assertIn(f"<title>{name}</title>", svg)
        self.assertIn(name[:45] + "...", svg)

    def test_tabs_target_sections_in_the_same_svg(self):
        svg = ET.fromstring(update_profile.render_svg([self.make_repo("demo")]))
        tabs = [el for el in svg.iter() if "data-tab" in el.attrib]
        self.assertEqual([el.attrib["data-tab"] for el in tabs],
                         ["overview", "projects", "about", "interests", "contact"])
        for tab in tabs:
            key = tab.attrib["data-tab"]
            self.assertEqual(tab.attrib["href"], "#" + key)
            section = next(el for el in svg.iter() if el.get("id") == key)
            self.assertGreater(int(section.get("data-height")), 0)

    def test_official_icon_is_embedded_unmodified(self):
        svg = ET.fromstring(update_profile.render_svg([]))
        icon = svg.find(".//{http://www.w3.org/2000/svg}image")
        self.assertIsNotNone(icon)
        prefix, payload = icon.attrib["href"].split(",", 1)
        self.assertEqual(prefix, "data:image/svg+xml;base64")
        with open(update_profile.POWERSHELL_ICON_PATH, "rb") as logo:
            self.assertEqual(base64.b64decode(payload), logo.read())

    def test_private_repositories_are_excluded(self):
        svg = update_profile.render_svg([self.make_repo("private-demo", private=True)])
        self.assertNotIn("private-demo", svg)

    def test_repo_descriptions_do_not_increase_svg_height(self):
        short = ET.fromstring(update_profile.render_svg([self.make_repo("demo", description="short")]))
        long = ET.fromstring(update_profile.render_svg([self.make_repo("demo", description="very long " * 100)]))
        self.assertEqual(short.get("height"), long.get("height"))
        projects = next(el for el in long.iter() if el.get("id") == "projects")
        self.assertIn("very long", "".join(projects.itertext()))

    def test_native_terminal_prompt_and_colors(self):
        svg = update_profile.render_svg([])
        self.assertIn("PowerShell 7.7.1", svg)
        self.assertIn("#0C0C0C", svg)
        self.assertIn('#F9F1A5">Get-Content</tspan>', svg)
        self.assertIn(update_profile.esc(update_profile.PROMPT), svg)

    def test_generated_svg_is_well_formed_and_escapes_text(self):
        svg = update_profile.render_svg([
            self.make_repo("safe-name", description="Research on <systems> & networking.")
        ])
        ET.fromstring(svg)
        self.assertIn("Research on &lt;systems&gt; &amp; networking.", svg)


if __name__ == "__main__":
    unittest.main()
