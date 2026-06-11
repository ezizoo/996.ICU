from argparse import ArgumentParser, _HelpAction
from pkgutil import get_data
from sys import exit
import json
import os

# Load license list from shared manifest
_SHARED_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "shared")
_MANIFEST_PATH = os.path.join(_SHARED_DIR, "licenses.json")

with open(_MANIFEST_PATH, "r", encoding="utf-8") as _f:
    _MANIFEST = json.load(_f)

LICENSES = _MANIFEST["licenses"]
LANGUAGE_ALIASES = _MANIFEST["language_aliases"]


def getparser():
    parser = ArgumentParser(
        prog="gen-license",
        description="tools to create license file, support GitHub LICENSE code.",
    )

    parser.add_argument(
        "code", help="LICENSE Code, --list to see", choices=LICENSES,
        nargs="?", const=None
    )

    parser.add_argument(
        "--list", dest="list", help="Show supported LICENSE Codes", required=False,
        action="store_true"
    )

    parser.add_argument(
        "--996icu", dest="icu", help="Expand LICENSE with 996ICU LICENSE, Choose a language vesion or default zh-cn",
        required=False, nargs="?", const="zh-cn", default=None,
        choices=["en-us", "zh-cn"]
    )

    return parser


def select_template(language_code):
    """choose a 996icu LICENSE template according to *language_code*
    """
    resolved = LANGUAGE_ALIASES.get(language_code, language_code)

    template = get_data(
        __package__,
        "licenses/996.icu.template.{}.txt".format(resolved)
    ).decode("utf-8")

    return template


def main():
    parser = getparser()
    args = parser.parse_args()

    if args.list:
        for license in LICENSES:
            print(license)

        exit(0)
    else:  # main

        # if no args input, show help and exit
        if args.code is None:
            parser.print_help()
            parser.exit()

        resource = get_data(
            __package__,
            "licenses/{code}.txt".format(code=args.code)
        ).decode("utf-8")

        if args.icu is not None:  # --996icu option enabled
            template = select_template(args.icu)

            output = template.format(
                other=args.code,
                content=resource
            ).encode("utf-8")

        else:  # common license
            output = resource.encode("utf-8")

        with open("LICENSE", "wb") as file:
            file.write(output)

        exit(0)
