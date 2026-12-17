"""核对公开清单的 N 网编号、独立 GitHub 来源及页面汇总。"""

import json
import re
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from scripts.mod_catalog import (
    ROOT,
    includedMods,
    loadCatalog,
    renderGameDetails,
    renderSummary,
    supportedMods,
)


def githubMod(repository="example/menu"):
    return {
        "id": repository,
        "name": "菜单模组",
        "url": f"https://github.com/{repository}",
        "source_type": "author_github_commit",
        "source_repository": f"https://github.com/{repository}",
        "source_commit": "a" * 40,
        "version_kind": "github_commit",
        "version": "git:" + "a" * 40,
        "scope": "设置菜单与开关",
        "dictionary_status": "partial",
        "source_checked": True,
        "requires_reframework": True,
        "translation_path_verified": True,
        "hook_evidence": [{"file": "menu.lua", "line": 12, "chain": "re.on_draw_ui → imgui.checkbox"}],
        "dictionary_refs": [{"kind": "exact", "key": "Menu"}],
    }


def nexusMod(mid=42, repository="example/nexus-menu"):
    mod = githubMod(repository)
    mod.update(id=mid, url=f"https://www.nexusmods.com/testgame/mods/{mid}")
    return mod


def catalogWith(game):
    return {"games": [game], "updated_at": "2026-12-17", "criteria": "按实际菜单核对。"}


def loadTemporaryCatalog(catalog):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "mod-support.json").write_text(json.dumps(catalog), encoding="utf8")
        (root / "translations.txt").write_text("Menu=菜单\n", encoding="utf8")
        (root / "hash_dict.txt").write_text("", encoding="utf8")
        return loadCatalog(root)


class ModCatalogTests(unittest.TestCase):
    def testPublishedNumbersMatchCatalogLinks(self):
        catalog = loadCatalog(ROOT)
        page = (ROOT / "docs/mod-support.md").read_text("utf-8")
        links = re.findall(r"^\| \[#(\d+) .+?\]\((https://[^)]+)\)", page, re.MULTILINE)
        expected = [(str(mod["id"]), mod["url"]) for game in catalog["games"] for mod in includedMods(game)]
        self.assertEqual(links, expected)

    def testGithubModsKeepNexusNumbersAndAppearInSummaryAndDetails(self):
        game = {"id": "testgame", "name": "测试游戏", "mods": [nexusMod()], "github_mods": [githubMod()]}
        catalog = loadTemporaryCatalog(catalogWith(game))
        current = catalog["games"][0]
        self.assertEqual([mod["id"] for mod in includedMods(current)], [42])
        self.assertEqual(len(supportedMods(current)), 2)
        summary = renderSummary(catalog)
        self.assertIn("当前记录 **2 个**", summary)
        self.assertIn("| [测试游戏](docs/mod-support.md#testgame) | 2 个 |", summary)
        details = "\n".join(renderGameDetails(current))
        self.assertIn("当前收录 **2 个**", details)
        self.assertIn("[#42 菜单模组](https://www.nexusmods.com/testgame/mods/42)", details)
        self.assertIn("[菜单模组](https://github.com/example/menu)", details)
        self.assertIn(f"[`aaaaaaaa`](https://github.com/example/menu/tree/{'a' * 40})", details)
        self.assertNotIn("#example/menu", details)

    def testGithubOnlyGameDoesNotShowEmptyNexusTable(self):
        game = {"id": "testgame", "name": "测试游戏", "mods": [], "github_mods": [githubMod()]}
        loadTemporaryCatalog(catalogWith(game))
        details = "\n".join(renderGameDetails(game))
        self.assertIn("GitHub 独立模组", details)
        self.assertNotIn("N 网编号", details)
        self.assertNotIn("当前尚无", details)

    def testGithubRecordsRejectUnstableOrMismatchedSourceIdentity(self):
        invalid = [
            {"id": 42},
            {"id": "../menu"},
            {"url": "https://github.com/example/menu?token=temporary"},
            {"url": "https://github.com/example/menu/tree/main"},
            {"source_repository": "https://github.com/other/menu"},
            {"source_commit": "main"},
            {"source_type": "nexus_archive", "sha256": "b" * 64, "version_kind": "file"},
            {"sha256": "b" * 64},
            {"local_path": "menu.lua"},
        ]
        for changes in invalid:
            with self.subTest(changes=changes):
                mod = githubMod() | changes
                game = {"id": "testgame", "name": "测试游戏", "mods": [], "github_mods": [mod]}
                with self.assertRaises(ValueError):
                    loadTemporaryCatalog(catalogWith(game))

    def testGithubRecordsRequireReviewedUiAndValidDictionaryReferences(self):
        invalid = [
            {"translation_path_verified": False},
            {"source_checked": False},
            {"hook_evidence": []},
            {"dictionary_refs": [{"kind": "exact", "key": "Missing"}]},
        ]
        for changes in invalid:
            with self.subTest(changes=changes):
                game = {
                    "id": "testgame",
                    "name": "测试游戏",
                    "mods": [],
                    "github_mods": [githubMod() | changes],
                }
                with self.assertRaises(ValueError):
                    loadTemporaryCatalog(catalogWith(game))

    def testDuplicateGithubRepositoryIsRejectedAcrossBothSourceLists(self):
        duplicates = [
            {"mods": [], "github_mods": [githubMod(), githubMod("EXAMPLE/Menu")]},
            {"mods": [nexusMod(repository="example/menu")], "github_mods": [githubMod()]},
        ]
        for entries in duplicates:
            with self.subTest(entries=entries):
                game = {"id": "testgame", "name": "测试游戏"} | entries
                with self.assertRaisesRegex(ValueError, "重复记录作者仓库"):
                    loadTemporaryCatalog(catalogWith(game))

    def testIndependentNexusIdsCanStillShareAnAuthorRepository(self):
        game = {"id": "testgame", "name": "测试游戏", "mods": [nexusMod(41), nexusMod(42)]}
        self.assertEqual(len(loadTemporaryCatalog(catalogWith(game))["games"][0]["mods"]), 2)

    def testOneGithubModCanSupportSeveralGames(self):
        first = {"id": "testgame", "name": "测试游戏", "mods": [], "github_mods": [githubMod()]}
        second = deepcopy(first)
        second.update(id="othergame", name="另一游戏")
        catalog = catalogWith(first)
        catalog["games"].append(second)
        loaded = loadTemporaryCatalog(catalog)
        self.assertIn("当前记录 **2 个**", renderSummary(loaded))
