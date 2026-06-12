import re

__version__ = "1.0.4"
__version_info__ = (1, 0, 4)

HANZI_REGEX = re.compile(
    "["
    "\u3400-\u4dbf"
    "\u4e00-\u9fff"
    "\uf900-\ufaff"
    "\U00020000-\U0002a6df"
    "\U0002a700-\U0002b73f"
    "\U0002b740-\U0002b81f"
    "\U0002b820-\U0002ceaf"
    "\U0002ceb0-\U0002ebef"
    "\U00030000-\U0003134f"
    "]"
)


def get_version():
    return __version__


def is_hanzi_text(text):
    return bool(HANZI_REGEX.search(str(text)))
