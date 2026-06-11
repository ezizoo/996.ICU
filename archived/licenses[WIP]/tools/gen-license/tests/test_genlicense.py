"""Unit tests for the gen-license (genlicense) module.

Tests cover:
- LICENSES constant validation
- Argument parser configuration (getparser)
- Template selection logic (select_template)
- Main CLI function behavior (main)
"""

import os
import sys
import tempfile
from unittest import mock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from genlicense import LICENSES, getparser, select_template, main


class TestLicensesConstant:
    """Tests for the LICENSES list."""

    def test_licenses_is_list(self):
        assert isinstance(LICENSES, list)

    def test_licenses_not_empty(self):
        assert len(LICENSES) > 0

    def test_licenses_contains_known_entries(self):
        expected = [
            "agpl-3.0",
            "apache-2.0",
            "bsd-2-clause",
            "bsd-3-clause",
            "epl-2.0",
            "gpl-2.0",
            "gpl-3.0",
            "lgpl-2.1",
            "lgpl-3.0",
            "mit",
            "mpl-2.0",
            "unlicenses",
            "996icu-0.1",
        ]
        for entry in expected:
            assert entry in LICENSES

    def test_licenses_all_strings(self):
        for license_code in LICENSES:
            assert isinstance(license_code, str)

    def test_licenses_no_duplicates(self):
        assert len(LICENSES) == len(set(LICENSES))


class TestGetParser:
    """Tests for the getparser() function."""

    def test_returns_argument_parser(self):
        from argparse import ArgumentParser
        parser = getparser()
        assert isinstance(parser, ArgumentParser)

    def test_parser_prog_name(self):
        parser = getparser()
        assert parser.prog == "gen-license"

    def test_parser_accepts_license_code(self):
        parser = getparser()
        args = parser.parse_args(["mit"])
        assert args.code == "mit"

    def test_parser_accepts_all_license_codes(self):
        parser = getparser()
        for code in LICENSES:
            args = parser.parse_args([code])
            assert args.code == code

    def test_parser_rejects_invalid_code(self):
        parser = getparser()
        with pytest.raises(SystemExit):
            parser.parse_args(["invalid-license"])

    def test_parser_list_flag(self):
        parser = getparser()
        args = parser.parse_args(["--list"])
        assert args.list is True

    def test_parser_list_default_false(self):
        parser = getparser()
        args = parser.parse_args(["mit"])
        assert args.list is False

    def test_parser_996icu_flag_with_value(self):
        parser = getparser()
        args = parser.parse_args(["mit", "--996icu", "en-us"])
        assert args.icu == "en-us"

    def test_parser_996icu_flag_zh_cn(self):
        parser = getparser()
        args = parser.parse_args(["mit", "--996icu", "zh-cn"])
        assert args.icu == "zh-cn"

    def test_parser_996icu_flag_default_zh_cn(self):
        parser = getparser()
        args = parser.parse_args(["mit", "--996icu"])
        assert args.icu == "zh-cn"

    def test_parser_996icu_not_set(self):
        parser = getparser()
        args = parser.parse_args(["mit"])
        assert args.icu is None

    def test_parser_996icu_rejects_invalid_language(self):
        parser = getparser()
        with pytest.raises(SystemExit):
            parser.parse_args(["mit", "--996icu", "fr-fr"])

    def test_parser_no_args_code_is_none(self):
        parser = getparser()
        args = parser.parse_args([])
        assert args.code is None


class TestSelectTemplate:
    """Tests for the select_template() function."""

    def test_zh_cn_returns_template(self):
        template = select_template("zh-cn")
        assert isinstance(template, str)
        assert len(template) > 0

    def test_en_us_returns_template(self):
        template = select_template("en-us")
        assert isinstance(template, str)
        assert len(template) > 0

    def test_zh_maps_to_zh_cn(self):
        template_zh = select_template("zh")
        template_zh_cn = select_template("zh-cn")
        assert template_zh == template_zh_cn

    def test_zh_hans_maps_to_zh_cn(self):
        template_hans = select_template("zh-hans")
        template_zh_cn = select_template("zh-cn")
        assert template_hans == template_zh_cn

    def test_en_maps_to_en_us(self):
        template_en = select_template("en")
        template_en_us = select_template("en-us")
        assert template_en == template_en_us

    def test_unknown_language_defaults_to_zh_cn(self):
        template_unknown = select_template("unknown-lang")
        template_zh_cn = select_template("zh-cn")
        assert template_unknown == template_zh_cn

    def test_template_contains_placeholder_other(self):
        template = select_template("en-us")
        assert "{other}" in template

    def test_template_contains_placeholder_content(self):
        template = select_template("en-us")
        assert "{content}" in template

    def test_zh_cn_template_contains_placeholders(self):
        template = select_template("zh-cn")
        assert "{other}" in template
        assert "{content}" in template


class TestMain:
    """Tests for the main() CLI function."""

    def test_list_prints_all_licenses(self, capsys):
        with mock.patch("sys.argv", ["gen-license", "--list"]):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 0
        captured = capsys.readouterr()
        for license_code in LICENSES:
            assert license_code in captured.out

    def test_generate_mit_creates_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            license_path = os.path.join(tmpdir, "LICENSE")
            with mock.patch("sys.argv", ["gen-license", "mit"]):
                orig_cwd = os.getcwd()
                try:
                    os.chdir(tmpdir)
                    with pytest.raises(SystemExit) as exc_info:
                        main()
                    assert exc_info.value.code == 0
                finally:
                    os.chdir(orig_cwd)
            assert os.path.exists(license_path)
            with open(license_path, "rb") as f:
                content = f.read().decode("utf-8")
            assert "MIT" in content or "Permission" in content

    def test_generate_apache_creates_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            license_path = os.path.join(tmpdir, "LICENSE")
            with mock.patch("sys.argv", ["gen-license", "apache-2.0"]):
                orig_cwd = os.getcwd()
                try:
                    os.chdir(tmpdir)
                    with pytest.raises(SystemExit) as exc_info:
                        main()
                    assert exc_info.value.code == 0
                finally:
                    os.chdir(orig_cwd)
            assert os.path.exists(license_path)
            with open(license_path, "rb") as f:
                content = f.read().decode("utf-8")
            assert "Apache" in content

    def test_generate_mit_with_996icu(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            license_path = os.path.join(tmpdir, "LICENSE")
            with mock.patch("sys.argv", ["gen-license", "mit", "--996icu", "en-us"]):
                orig_cwd = os.getcwd()
                try:
                    os.chdir(tmpdir)
                    with pytest.raises(SystemExit) as exc_info:
                        main()
                    assert exc_info.value.code == 0
                finally:
                    os.chdir(orig_cwd)
            assert os.path.exists(license_path)
            with open(license_path, "rb") as f:
                content = f.read().decode("utf-8")
            assert "996ICU" in content or "996" in content
            assert "MIT" in content or "Permission" in content

    def test_generate_mit_with_996icu_zh_cn(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            license_path = os.path.join(tmpdir, "LICENSE")
            with mock.patch("sys.argv", ["gen-license", "mit", "--996icu", "zh-cn"]):
                orig_cwd = os.getcwd()
                try:
                    os.chdir(tmpdir)
                    with pytest.raises(SystemExit) as exc_info:
                        main()
                    assert exc_info.value.code == 0
                finally:
                    os.chdir(orig_cwd)
            assert os.path.exists(license_path)
            with open(license_path, "rb") as f:
                content = f.read().decode("utf-8")
            assert "996" in content

    def test_no_args_shows_help(self, capsys):
        with mock.patch("sys.argv", ["gen-license"]):
            with pytest.raises(SystemExit):
                main()
        captured = capsys.readouterr()
        assert "gen-license" in captured.out or "usage" in captured.out.lower()

    def test_generate_all_licenses(self):
        """Ensure every license in LICENSES can be generated without error."""
        for license_code in LICENSES:
            with tempfile.TemporaryDirectory() as tmpdir:
                with mock.patch("sys.argv", ["gen-license", license_code]):
                    orig_cwd = os.getcwd()
                    try:
                        os.chdir(tmpdir)
                        with pytest.raises(SystemExit) as exc_info:
                            main()
                        assert exc_info.value.code == 0, (
                            f"Failed to generate license: {license_code}"
                        )
                    finally:
                        os.chdir(orig_cwd)
                license_path = os.path.join(tmpdir, "LICENSE")
                assert os.path.exists(license_path), (
                    f"LICENSE file not created for: {license_code}"
                )

    def test_generate_all_licenses_with_996icu_en_us(self):
        """Ensure every license combined with 996icu en-us works."""
        for license_code in LICENSES:
            with tempfile.TemporaryDirectory() as tmpdir:
                with mock.patch(
                    "sys.argv", ["gen-license", license_code, "--996icu", "en-us"]
                ):
                    orig_cwd = os.getcwd()
                    try:
                        os.chdir(tmpdir)
                        with pytest.raises(SystemExit) as exc_info:
                            main()
                        assert exc_info.value.code == 0, (
                            f"Failed for {license_code} with --996icu en-us"
                        )
                    finally:
                        os.chdir(orig_cwd)
