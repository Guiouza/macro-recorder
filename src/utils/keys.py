from re import compile
from pynput.keyboard import Key
from pynput.mouse import Button


RE_ALL_CHARS = compile(
    r"(?P<simple>\"'\"|'[^'\s\\]'|'\\\\')|(?P<accent>\['[´`~^¨]'\])|(?P<hexcode>'\\x[0-9a-fA-f]+')|(?P<unknow><[0-9]+>)"
)
RE_SIMPLE_CHARS = compile(r"\"'\"|'[^'\s\\]'|'\\\\'")
RE_ACCENTS = compile(r"\['[´`~^¨]'\]")
RE_HEXCODE = compile(r"'\\x[0-9a-fA-f]+'")
RE_UNKNOW = compile(r"<[0-9]+>")

def ischar(text: str) -> bool:
    return RE_ALL_CHARS.fullmatch(text) is not None

def keyparser(key):
    skey = str(key)
    if key == Key.space:
        return ' '
    if key in Key:
        return key
    elif RE_SIMPLE_CHARS.fullmatch(skey):
        return skey[1]
    elif RE_ACCENTS.fullmatch(skey):
        return skey[2:-2]
    elif RE_HEXCODE.fullmatch(skey):
        return chr(int(skey[3:-1], 16) - 1 + ord('a')) # ord('a')-1 is the offset
    elif RE_UNKNOW.fullmatch(skey):
        print(int(skey[2:-1]))
        print(ord('a'))
        return chr(int(skey[1:-1]) - 65 + ord('a')) # ord('a')-65 is the offset

def btnparser(btn: Button):
    sbtn = str(btn)
    return sbtn[7:]
