# coding:utf-8
import pytest

from hanzipy.decomposer import HanziDecomposer


@pytest.fixture
def hanzi_decomposer():
    return HanziDecomposer()


def test_one_component_aliases_do_not_stop_radical_decomposition(hanzi_decomposer):
    result = hanzi_decomposer.decompose("\u662f")

    assert result["radical"] == ["\u65e5", "\u4e00", "\u6b62"]
    assert "\u9fb0" not in result["radical"]


def test_known_numeric_placeholders_resolve_in_radical_decomposition(
    hanzi_decomposer,
):
    result = hanzi_decomposer.decompose("\u7231")

    assert "No glyph available" not in result["radical"]
    assert result["radical"] == ["\u722b", "\u5196", "\u5341", "\u53c8"]


def test_cjk_strokes_have_generated_meanings(hanzi_decomposer):
    assert hanzi_decomposer.get_radical_meaning("\u31d2") == "stroke p"


def test_get_characters_with_component_does_not_print_index(
    hanzi_decomposer, capsys
):
    hanzi_decomposer.get_characters_with_component("\u56d7")

    assert capsys.readouterr().out == ""


def test_decompose_many_accepts_extension_components(hanzi_decomposer):
    result = hanzi_decomposer.decompose_many("\U00020087")

    assert result["\U00020087"]["radical"] == ["\u5341"]
