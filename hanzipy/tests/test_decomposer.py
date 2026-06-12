# coding:utf-8
import json
from pathlib import Path

import pytest

from hanzipy.decomposer import HanziDecomposer
from hanzipy.exceptions import NotAHanziCharacter

CURRENT_DIR = BASE_DIR = Path(__file__).parent.parent


@pytest.fixture
def hanzi_decomposer():
    return HanziDecomposer()


class TestDecomposer:
    def test_decompose(self, hanzi_decomposer):
        decomposition_keys = ["character", "once", "radical", "graphical"]
        result = hanzi_decomposer.decompose("\u662f")

        assert list(result.keys()) == decomposition_keys
        assert result == {
            "character": "\u662f",
            "once": ["\u65e5", "\U00024d13"],
            "radical": ["\u65e5", "\u4e00", "\u6b62"],
            "graphical": [
                "\u5182",
                "\u4e00",
                "\u4e00",
                "\u4e00",
                "\u4e28",
                "\u4e00",
                "\u4e28",
                "\u4e00",
            ],
        }

        result = hanzi_decomposer.decompose("\u7231")

        assert list(result.keys()) == decomposition_keys
        assert result == {
            "character": "\u7231",
            "once": ["No glyph available", "\u53cb"],
            "radical": ["\u722b", "\u5196", "\u5341", "\u53c8"],
            "graphical": ["\u722b", "\u5182", "\u4e00", "\u4e28", "\u31c7", "\u31cf"],
        }

    def test_decompose_decomposition_type(self, hanzi_decomposer):
        decomposition_keys = ["character", "components"]
        result = hanzi_decomposer.decompose("\u662f", 1)

        assert list(result.keys()) == decomposition_keys
        assert result == {
            "character": "\u662f",
            "components": ["\u65e5", "\U00024d13"],
        }

    def test_decompose_many(self, hanzi_decomposer):
        phrase = "\u662f\u7684"
        result = hanzi_decomposer.decompose_many(phrase)

        assert list(result.keys()) == [char for char in phrase]
        assert result == {
            "\u662f": {
                "character": "\u662f",
                "graphical": [
                    "\u5182",
                    "\u4e00",
                    "\u4e00",
                    "\u4e00",
                    "\u4e28",
                    "\u4e00",
                    "\u4e28",
                    "\u4e00",
                ],
                "once": ["\u65e5", "\U00024d13"],
                "radical": ["\u65e5", "\u4e00", "\u6b62"],
            },
            "\u7684": {
                "character": "\u7684",
                "graphical": [
                    "\u5182",
                    "\u4e00",
                    "\u4e00",
                    "\u31d2",
                    "\u31c6",
                    "\u31d2",
                    "\u4e36",
                ],
                "once": ["\u767d", "\u52fa"],
                "radical": ["\u767d", "\u52f9", "\u4e36"],
            },
        }

        phrase = "\u5e73\u4eee\u540d"
        result = hanzi_decomposer.decompose_many(phrase)

        assert list(result.keys()) == [char for char in phrase]
        assert result == {
            "\u5e73": {
                "character": "\u5e73",
                "once": ["\u5e72", "\u4e37"],
                "radical": ["\u5e72", "\u4e37"],
                "graphical": ["\u4e00", "\u4e00", "\u4e28", "\u31d2"],
            },
            "\u4eee": {
                "character": "\u4eee",
                "once": ["\u4ebb", "\u53cd"],
                "radical": ["\u4ebb", "\u2e81", "\u53c8"],
                "graphical": ["\u31d2", "\u4e28", "\u4e3f", "\u31d2", "\u31c7", "\u31cf"],
            },
            "\u540d": {
                "character": "\u540d",
                "once": ["\u5915", "\u53e3"],
                "radical": ["\u5915", "\u53e3"],
                "graphical": ["\u31c6", "\u31d2", "\u4e36", "\u5182", "\u4e00"],
            },
        }

        with pytest.raises(NotAHanziCharacter):
            phrase = "test phrase"
            hanzi_decomposer.decompose_many(phrase)

        with pytest.raises(NotAHanziCharacter):
            phrase = "\ud55c\uae00"
            hanzi_decomposer.decompose_many(phrase)

        with pytest.raises(NotAHanziCharacter):
            phrase = "\u3072\u3089\u304c\u306a"
            hanzi_decomposer.decompose_many(phrase)

    def test_is_radical(self, hanzi_decomposer):
        result = hanzi_decomposer.is_radical("\u662f")
        assert result is False

        result = hanzi_decomposer.is_radical("\u4e00")
        assert result is True

        result = hanzi_decomposer.is_radical("\u31d2")
        assert result is True

        result = hanzi_decomposer.is_radical("test")
        assert result is False

    def test_all_radicals(self, hanzi_decomposer):
        radical_filepath = "{}/data/radical_with_meanings.json".format(CURRENT_DIR)
        with open(radical_filepath, encoding="utf-8") as radicals_file:
            radicals = json.load(radicals_file)
            for radical in radicals.keys():
                assert hanzi_decomposer.is_radical(radical) is True

    def test_get_radical_meaning(self, hanzi_decomposer):
        result = hanzi_decomposer.get_radical_meaning("\u4e00")
        assert result == "one"

        result = hanzi_decomposer.get_radical_meaning("\u31d2")
        assert result == "stroke p"

        result = hanzi_decomposer.get_radical_meaning("test")
        assert result is None

    def test_get_characters_with_component(self, hanzi_decomposer):
        result = hanzi_decomposer.get_characters_with_component("\u56d7")
        assert result == [
            "\u56fd",
            "\u56e0",
            "\u897f",
            "\u56de",
            "\u56db",
            "\u53e3",
            "\u56e2",
            "\u56fe",
            "\u56f4",
            "\u56fa",
            "\u56f0",
            "\u56ed",
            "\u5706",
            "\u5708",
            "\u56da",
            "\u5703",
            "\u571c",
            "\u56ff",
            "\u5709",
            "\u56e4",
            "\u5704",
            "\u56f9",
            "\u56e1",
            "\u56eb",
            "\u56f5",
            "\u56dd",
            "\u570a",
            "\u91e6",
        ]

        result = hanzi_decomposer.get_characters_with_component("test")
        assert result is None

    def test_component_exists(self, hanzi_decomposer):
        result = hanzi_decomposer.component_exists("\u4e42")
        assert result is True

        result = hanzi_decomposer.component_exists("toto")
        assert result is False
