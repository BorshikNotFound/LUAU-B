#!/usr/bin/env python3
#
# LUAU:B
# LUAU: BORSHIKIFIED
# BY BorshikNotFound
# https://borshik.is-a.dev/luaub

from PySide6 import QtWidgets, QtGui, QtCore
import random
import os
import sys
import string as streeeng
import uuid
import math

version = "shik/dev-0.2"

if len(sys.argv) < 2:
    print("No script specified. Use --help for usage.")
    sys.exit(1)

script = os.path.abspath(sys.argv[1])
verbose = ("-v" in sys.argv) or ("-rv" in sys.argv) or ("-vr" in sys.argv)

# terminal bs
if sys.argv[1] == "--help" or sys.argv[1] == "/?":
    print(f"""\033[1;31mLuau: Borshikified\033[0m
{__file__}

\033[1mluaub\033[0m <script> <-- Runs <script>
\033[1mluaub\033[0m <script> -v <-- Runs <script>, prints debug data
\033[1mluaub\033[0m -r <string> <-- Executes the code from the string of text

\033[1mluaub\033[0m --help <-- Opens this menu
\033[1mluaub\033[0m --version <-- Returns Luau:B version""")
    sys.exit(0)
if sys.argv[1] == "--version":
    print(version)
    sys.exit(0)
if not os.path.isfile(script) and sys.argv[1] != "-r":
    print("\033[1;31mFATAL:\033[0m Invalid script path")
    sys.exit(1)


contents = ""
if sys.argv[1] != "-r" and sys.argv[1] != "-rv" and sys.argv[1] != "-vr":
    try:
        with open(script, "r", encoding="utf-8") as file:
            contents = file.read()
    except OSError as e:
        print(f"\033[1;31mFATAL:\033[0m failed to read script\n(OSError; {e})")
        sys.exit(1)
else:
    if len(sys.argv) == 3:
        rcontents = ""

        x = 2
        while len(sys.argv) > x:
            rcontents += sys.argv[x]
            x += 1

        contents = rcontents
        script = "<Luau:B -r>"
    else:
        print(f"\033[1;31mFATAL:\033[0m expected one string after -r")
        sys.exit(1)

if contents.strip().lower() == "hey patrick i thought of something funnier than 24": # yes this is an easter egg
    print("25")
    sys.exit(0)


keywords = ["if", "end", "then", "while", "function", "break", "continue", "return", "else", "elseif", "for", "do", "in", "local", "and", "or", "not", "repeat", "until"]
def lexer ():
    result = []

    def getline (n):
        linenumber = 1
        for index in range(len(contents)):
            if index > n:
                break

            if contents[index] == "\n":
                linenumber += 1
        return linenumber

    instring, incomment, escaped, lastescaped = False, False, False, False
    rstring, stringtype, commenttype, last = "", "", "", ""
    divider = [" ", "(", "[", "{", ")", "]", "}", "\n", "\t", ".", ",", ":", ";"]
    x = 0
    while x < len(contents):
        char = contents[x]

        if incomment and commenttype ==  "--":
            if char == "\n":
                incomment = False
                last = char
                lastescaped, escaped = False, False
                x += 1
                continue
            else:
                last = ""
                x += 1
                continue
        if incomment and commenttype == "[[":
            if len(contents) > x + 1:
                if contents[x] == "]" and contents[x+1] == "]":
                    incomment = False
                    last = char
                    lastescaped, escaped = False, False
                    x += 2
                    continue
                else:
                    last = ""
                    x += 1
                    continue
            else:
                print(f"\033[1;31mFATAL:\033[0m Unterminated multiline comment\n\033[90m{script}\033[0m")
                sys.exit(1)

        if not (instring or escaped):
            if len(contents) > x + 3:
                if char == "-" and contents[x+1] == "-" and contents[x+2] == "[" and contents[x+3] == "[":
                    incomment = True
                    commenttype = "[["
                    x += 4
                    continue
        if char == "-" and last == "-" and not (escaped or lastescaped) and not instring:
            incomment = True
            commenttype = "--"
            x += 1
            if result and (result[-1][0] == "operator" and result[-1][1] == "-"): result.pop(-1)
            continue

        if not (instring and stringtype == "[[") and char == "\n":
            if instring:
                print(f"\033[1;31mFATAL:\033[0m Unterminated string\n\033[1m{script}, line {getline(x)}\033[0m")
                sys.exit(1)
            lastescaped = escaped
            last, escaped = char, False
            x += 1
            continue
        if char == "\\" and not escaped and not (instring and stringtype == "[["):
            lastescaped = escaped
            last, escaped = char, True
            x += 1
            continue

        if instring:
            if char == stringtype and stringtype != "[[" and not escaped:
                result.append(["string", rstring, getline(x)])
                rstring, stringtype, last = "", "", char
                lastescaped = escaped
                escaped = False
                instring = False
                x += 1
                continue
            if char == "]" and last == char and stringtype == "[[":
                rstring = rstring[:-1]
                if result and (result[-1][0] == "symbol" and result[-1][1] == "["): result.pop(-1)
                result.append(["string", rstring, getline(x)])
                rstring, stringtype, last = "", "", char
                lastescaped = escaped
                escaped = False
                instring = False
                x += 1
                continue

            if char == "n" and escaped and stringtype != "[[":
                rstring += "\n"
                last = "n"
                lastescaped = True
                escaped = False
                x += 1
                continue
            if char == "t" and escaped and stringtype != "[[":
                rstring += "\t"
                last = "t"
                lastescaped = True
                escaped = False
                x += 1
                continue

            rstring += char
            last = char
            lastescaped = escaped
            escaped = False
            x += 1
            continue

        if char in ["\"", "'"]:
            if not escaped:
                instring = True
                stringtype = char
                rstring = ""
                x += 1
                continue
        if char == "[" and last == char:
            if not (escaped or lastescaped):
                instring = True
                stringtype = "[["
                rstring = ""
                x += 1
                continue

        tcontinue = False
        if char == "/" and not escaped:
            if x + 1 < len(contents):
                if contents[x+1] == "/":
                    result.append(["operator", "//", getline(x)])
                    x += 2
                    lastescaped = False
                    last = "/"
                    continue
        for check in ["=", "<", ">", "+", "-", "/", "*"]:
            if char == check and not escaped:
                if x + 1 < len(contents):
                    if contents[x+1] == "=":
                        result.append(["operator", f"{check}=", getline(x)])
                        last = "="
                        x += 2
                        tcontinue = True
                        lastescaped = False
                        continue
                    else:
                        result.append(["operator", check, getline(x)])
                        x += 1
                        tcontinue = True
                        last = check
                        lastescaped = False
                        continue
                else:
                    result.append(["operator", check, getline(x)])
                    x += 1
                    tcontinue = True
                    last = check
                    lastescaped = False
                    continue
        if tcontinue == True: continue
        if char == "~" and not escaped:
            if x + 1 < len(contents):
                if contents[x+1] == "=":
                    result.append(["operator", "~=", getline(x)])
                    last = "="
                    x += 2
                    lastescaped = False
                    continue
        if char == "." and not escaped:
            if x + 2 < len(contents):
                if contents[x+2] == contents[x+1] and contents[x+1] == ".":
                    result.append(["operator", "...", getline(x)])
                    last = "."
                    x += 3
                    lastescaped = False
                    continue
                elif contents[x+2] == "=" and contents[x+1] == ".":
                    result.append(["operator", "..=", getline(x)])
                    last = "="
                    x += 3
                    lastescaped = False
                    continue
                else:
                    if contents[x+1] == ".":
                        result.append(["operator", "..", getline(x)])
                        last = "."
                        x += 2
                        lastescaped = False
                        continue
                    else:
                        result.append(["symbol", ".", getline(x)])
                        last = "."
                        x += 1
                        lastescaped = False
                        continue
            else:
                if x + 1 < len(contents):
                    if contents[x+1] == ".":
                        result.append(["operator", "..", getline(x)])
                        last = "."
                        x += 2
                        lastescaped = False
                        continue
                    else:
                        result.append(["symbol", ".", getline(x)])
                        last = "."
                        x += 1
                        lastescaped = False
                        continue
                else:
                    result.append(["symbol", ".", getline(x)])
                    last = "."
                    x += 1
                    lastescaped = False
                    continue
        tcontinue = False
        for check in ["^", "%", "#"]:
            if char == check and not escaped:
                result.append(["operator", check, getline(x)])
                last = check
                x += 1
                tcontinue = True
                lastescaped = False
                continue
        if tcontinue == True: continue
        tcontinue = False
        for check in ["(", ")", "{", "}", "[", "]", ",", ":", ";"]:
            if char == check and not escaped:
                result.append(["symbol", check, getline(x)])
                last = check
                x += 1
                tcontinue = True
                lastescaped = False
                continue
        if tcontinue == True: continue

        if not escaped:
            tokens = {"true": ["bool", "true", getline(x)], "True": ["bool", "true", getline(x)], "false": ["bool", "false", getline(x)], "False": ["bool", "false", getline(x)], "nil": ["nil", "nil", getline(x)]}

            tcontinue = False
            for valuetype, token in tokens.items():
                length = len(valuetype)

                if not len(contents) > x + length - 1: continue

                def check (valuetype, token):
                    nonlocal x, result, lastescaped, last

                    length = len(valuetype)
                    matches = (valuetype == contents[x:x+length])

                    if matches:
                        result.append(token)
                        x += length
                        lastescaped = False
                        last = valuetype[-1]
                    return matches

                if len(contents) > x + length and x != 0:
                    if not contents[x-1] in divider or not contents[x+length] in divider: continue

                    tcontinue = check(valuetype, token)
                if len(contents) > x + length and x == 0:
                    if not contents[x+length] in divider: continue

                    tcontinue = check(valuetype, token)
                if not len(contents) > x + length and x != 0:
                    if not contents[x-1] in divider: continue

                    tcontinue = check(valuetype, token)

            if tcontinue: continue
        if char in [str(n) for n in range(10)] and not escaped:
            candidate, includesexb = "", False
            for l in range(len(contents) - x):
                if not contents[x+l].lower() in ([str(n) for n in range(10)] + ["e", "x", "b", "-"]):
                    if "x" in candidate and contents[x+l].upper() in ([str(n) for n in range(10)] + ["A", "B", "C", "D", "E", "F"]):
                        candidate += contents[x+l].upper()
                        continue
                    break
                if contents[x+l] in ["e", "x", "b"]:
                    if includesexb == True:
                        break
                    else:
                        includesexb = True

                candidate += contents[x+l]

            if not includesexb:
                if "-" in candidate:
                    args = candidate.split("-")

                    result.append(["number", args[0], getline(x)])
                    x += len(args[0])
                    last = args[0][-1]
                    lastescaped = False
                    continue
                else:
                    result.append(["number", candidate, getline(x)])
                    x += len(candidate)
                    last = candidate[-1]
                    lastescaped = False
                    continue
            else:
                if "e" in candidate:
                    candidate = candidate.lower()
                    args = candidate.split("e")
                    if len(args) != 2 or args[1] == "":
                        print(f"\033[1;31mFATAL:\033[0m Invalid scientific notation format\nExample of the correct format: 12e4\n\033[90m{script}, line {getline(x)}\033[0m")
                        sys.exit(1)
                    try:
                        num = str(float(args[0]) * (10 ** int(args[1])))
                    except:
                        print(f"\033[1;31mFATAL:\033[0m Failed to convert {candidate} to scientific notation.\n\033[90m{script}, line {getline(x)}\033[0m")
                        sys.exit(1)

                    result.append(["number", num, getline(x)])
                    x += len(candidate)
                    last = args[1][-1]
                    lastescaped = False
                    continue

                if len(candidate) > 2:
                    if candidate[0] + candidate[1].lower() == "0x":
                        num = 0

                        try:
                            num = str(int(candidate, 16))
                        except ValueError:
                            print(f"\033[1;31mFATAL:\033[0m Failed to convert {candidate} into Base 16 (Hexadecimals)\n\033[90m{script}, line {getline(x)}\033[0m")
                            sys.exit(1)

                        result.append(["number", num, getline(x)])
                        x += len(candidate)
                        last = candidate[-1]
                        lastescaped = False
                        continue
                    if candidate[0] + candidate[1].lower() == "0b":
                        num = 0

                        try:
                            num = str(int(candidate, 2))
                        except ValueError:
                            print(f"\033[1;31mFATAL:\033[0m Failed to convert {candidate} into Base 2 (Binary)\n\033[90m{script}, line {getline(x)}\033[0m")
                            sys.exit(1)

                        result.append(["number", num, getline(x)])
                        x += len(candidate)
                        last = candidate[-1]
                        lastescaped = False
                        continue
                else:
                    if "b" in candidate:
                        print(f"\033[1;31mFATAL:\033[0m Invalid binary format\nExample of the correct format: 0b11010\n\033[90m{script}, line {getline(x)}\033[0m")
                        sys.exit(1)
                    if "x" in candidate:
                        print(f"\033[1;31mFATAL:\033[0m Invalid base 16 format\nExample of the correct format: 0xA911\n\033[90m{script}, line {getline(x)}\033[0m")
                        sys.exit(1)

        if char in list(streeeng.ascii_letters) + ["_"] and not escaped:
            identifier = ""
            for n in range(len(contents) - x):
                if contents[x+n] in list(streeeng.ascii_letters) + list(streeeng.digits) + ["_"]:
                    identifier += contents[x+n]
                else:
                    break

            if identifier in keywords:
                isidentifier = False
                if len(contents) > x + len(identifier):
                    if contents[x+len(identifier)] == ".": isidentifier = True
                if x != 0:
                    if contents[x-1] == ".": isidentifier = True

                if isidentifier:
                    result.append(["identifier", identifier, getline(x)])
                    lastescaped = False
                    last = identifier[-1]
                    x += len(identifier)
                    continue
                else:
                    result.append(["keyword", identifier, getline(x)])
                    lastescaped = False
                    last = identifier[-1]
                    x += len(identifier)
                    continue
            else:
                result.append(["identifier", identifier, getline(x)])
                lastescaped = False
                last = identifier[-1]
                x += len(identifier)
                continue


        if not char in streeeng.ascii_letters + "01234567890_~*=-+/^#%.(){}[]\n\t:;\"',! ":
            print(f"WARNING: Unknown character {char!r}\n\033[90m{script}, line {getline(x)}\033[0m")

        last, lastescaped = char, escaped
        escaped = False
        x += 1

    if instring:
        print(f"\033[1;31mFATAL:\033[0m Unterminated string\n\033[90m{script}\033[0m")
        sys.exit(1)
    if result == []:
        print(f"\033[33mWARNING:\033[0m Empty script\n\033[90m{script}\033[0m")
        return

    if verbose == True: print(f"\033[1mLEXER TOKENS:\033[0m\n\n{result}")
    return result

def luauberror (*args): raise RUNTIMEEXCEPTION("\033[1;31mFATAL:\033[0m", *args, f"\n\033[90m{script}\033[0m")

class empty: pass
class RUNTIMEEXCEPTION (Exception): pass
class RUNTIMEOBJECT:
    def __init__ (self, name=None, parent=None):
        self.uniqueid = uuid.uuid4().hex
        self.parent = parent
        self.name = name
        self.children = {"IsA": self.IsA, "Destroy": self.Destroy, "Remove": self.Destroy, "Class": type(self).__name__, "UniqueId": self.uniqueid, "Parent": self.parent, "Name": self.name}
        self.destroyed = False

    def IsA (*args):
        if len(args) != 2:
            luauberror(f"object:IsA() takes only one argument")

        self, name = args[0], args[1]
        return (type(self).__name__ == name)

    def getchild (self, child):
        try:
            if isinstance(self.children[child], RUNTIMEOBJECT) and self.children[child].destroyed == True:
                luauberror(f"Attempted to access a destroyed object")

            return self.children[child]
        except KeyError:
            luauberror(f"'...{self.name}.{child}' does not exist")

    def setchild (self, child, value):
        self.children[child] = value

    def Destroy (*args):
        if len(args) != 1:
            luauberror(f"object:Destroy() takes only one argument")

        self.destroyed = True
        del self

class function:
    def __init__ (self, args, body, env):
        self.args = args
        self.body = body
        self.env = env

class table (RUNTIMEOBJECT):
    def __init__ (self, children, parent=None):
        super().__init__(parent)
        self.children = children

class DataModel (RUNTIMEOBJECT):
    def __init__ (self, parent=None):
        super().__init__(parent) #temporary

class Script (RUNTIMEOBJECT):
    def __init__ (self, source, parent=None):
        super().__init__(parent)

        self.children["Source"] = source
me = Script(contents, script)

class ENV:
    def __init__ (self, parent=None):
        self.parent = parent
        self.var = []
        self.exitonerror = True
        self.isfunction = False

    def hasvar (self, target):
        index = None
        for i, var in enumerate(self.var):
            if var[0] == target:
                index = i

        return index

    def getvar (self, target):
        if isinstance(target, varieable):
            target = target.name

        for var in self.var:
            if var[0] == target:
                return var[1]

        if not self.parent is None:
            return self.parent.getvar(target)
        else:
            return empty()

    def setvar (self, target, value, local=True):
        if isinstance(target, varieable):
                target = target.name

        if local:
            index = self.hasvar(target)

            if not index is None:
                self.var[index] = [target, value]
            else:
                self.var.append([target, value])
        else:
            cenv = self

            while True:
                if not cenv.hasvar(target) is None:
                    break

                if not cenv.parent is None:
                    cenv = cenv.parent
                else:
                    break

            cenv.setvar(target, value)

def istruthy (value): return value is not False and value is not None

def luaubprint (*args): print(*args)
def luaubwarn (*args): print("\033[33mWARNING:\033[0m", *args, f"\n\033[90m{script}\033[0m")

def wait (*args):
    if len(args) != 1: luauberror("wait() (or task.wait()) takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"wait() (or task.wait()) takes numbers, not {type(args[0]).__name__}")
    time.sleep(args[0])

rng = random.Random()
def deg (*args):
    if len(args) != 1: luauberror("math.deg() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.deg() takes numbers, not {type(args[0]).__name__}")
    return args[0] * 180/math.pi
def rad (*args):
    if len(args) != 1: luauberror("math.rad() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.rad() takes numbers, not {type(args[0]).__name__}")
    return args[0] * math.pi/180
def sin (*args):
    if len(args) != 1: luauberror("math.sin() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.sin() takes numbers, not {type(args[0]).__name__}")
    return math.sin(args[0])
def cos (*args):
    if len(args) != 1: luauberror("math.cos() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.cos() takes numbers, not {type(args[0]).__name__}")
    return math.cos(args[0])
def tan (*args):
    if len(args) != 1: luauberror("math.tan() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.tan() takes numbers, not {type(args[0]).__name__}")
    return math.tan(args[0])
def sinh (*args):
    if len(args) != 1: luauberror("math.sinh() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.sinh() takes numbers, not {type(args[0]).__name__}")
    return math.sinh(args[0])
def cosh (*args):
    if len(args) != 1: luauberror("math.cosh() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.cosh() takes numbers, not {type(args[0]).__name__}")
    return math.cosh(args[0])
def tanh (*args):
    if len(args) != 1: luauberror("math.tanh() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.tanh() takes numbers, not {type(args[0]).__name__}")
    return math.tanh(args[0])
def asin (*args):
    if len(args) != 1: luauberror("math.asin() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.asin() takes numbers, not {type(args[0]).__name__}")
    try:
        return math.asin(args[0])
    except ValueError:
        luauberror("invalid number for math.asin() (not in domain)")
def acos (*args):
    if len(args) != 1: luauberror("math.acos() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.acos() takes numbers, not {type(args[0]).__name__}")
    try:
        return math.acos(args[0])
    except ValueError:
        luauberror("invalid number for math.acos() (not in domain)")
def atan (*args):
    if len(args) != 1: luauberror("math.atan() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.atan() takes numbers, not {type(args[0]).__name__}")
    return math.atan(args[0])
def mabs (*args):
    if len(args) != 1: luauberror("math.abs() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.abs() takes numbers, not {type(args[0]).__name__}")
    return abs(args[0])
def msign (*args):
    if len(args) != 1: luauberror("math.sign() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.sign() takes numbers, not {type(args[0]).__name__}")
    r = 1
    if args[0] < 0:
        r = -1
    elif args[0] == 0:
        r = 0
    return r
def mfloor (*args):
    if len(args) != 1: luauberror("math.floor() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.floor() takes numbers, not {type(args[0]).__name__}")
    return math.floor(args[0])
def mceil (*args):
    if len(args) != 1: luauberror("math.ceil() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.ceil() takes numbers, not {type(args[0]).__name__}")
    return math.ceil(args[0])
def mround (*args):
    if len(args) != 1: luauberror("math.round() takes only one argument")
    if not type(args[0]) in (float, int): luauberror(f"math.round() takes numbers, not {type(args[0]).__name__}")
    return msign(args[0]) * mfloor(mabs(args[0])+0.5)
def fmod (*args):
    if len(args) != 2: luauberror("math.fmod() takes only two arguments")
    if not type(args[0]) in (float, int) or not type(args[1]) in (float, int): luauberror(f"math.fmod() takes numbers, not {type(args[0]).__name__} and {type(args[1]).__name__}")
    try:
        return math.fmod(args[0], args[1])
    except ValueError:
        luauberror("division by zero in math.fmod()")
def modf(*args):
    if len(args) != 1: luauberror("math.modf() takes only one argument")
    if type(args[0]) not in (float, int): luauberror(f"math.modf() takes numbers, not {type(args[0]).__name__}")
    return math.modf(args[0])
def mpow (*args):
    if len(args) != 2: luauberror("math.pow() takes only two arguments")
    if not type(args[0]) in (float, int) or not type(args[1]) in (float, int): luauberror(f"math.pow() takes numbers, not {type(args[0]).__name__} and {type(args[1]).__name__}")
    try:
        return math.pow(args[0], args[1])
    except (ValueError, ZeroDivisionError):
        return math.inf
def sqrt (*args):
    if len(args) != 1: luauberror("math.sqrt() takes only one argument")
    if type(args[0]) not in (float, int): luauberror(f"math.sqrt() takes numbers, not {type(args[0]).__name__}")
    try:
        return math.sqrt(args[0])
    except ValueError:
        return math.nan
def rand (*args):
    if len(args) == 0: return rng.random()
    elif len(args) == 1:
        if type(args[0]) not in (float, int): luauberror(f"math.random() takes numbers, not {type(args[0]).__name__}")
        return rng.randint(1, args[0])
    elif len(args) == 2:
        if not type(args[0]) in (float, int) or not type(args[1]) in (float, int): luauberror(f"math.random() takes numbers, not {type(args[0]).__name__} and {type(args[1]).__name__}")
        return rng.randint(args[0], args[1])
    else:
        luauberror("math.random() takes only 0, 1 or 2 arguments")
def isnan (*args):
    if len(args) != 1: luauberror("math.isnan() takes only one argument")
    return (args[0] == math.nan)
def isinf (*args):
    if len(args) != 1: luauberror("math.isinf() (or math.ishuge()) takes only one argument")
    return (args[0] == math.inf)
def isfinite (*args):
    if len(args) != 1: luauberror("math.isfinite() takes only one argument")
    return (args[0] != math.inf)
def mmin (*args):
    for arg in args:
        if not type(arg) in (int, float):
            luauberror(f"math.min() takes only numbers (not {type(arg).__name__})")
    return min(*args)
def mmax (*args):
    for arg in args:
        if not type(arg) in (int, float):
            luauberror(f"math.max() takes only numbers (not {type(arg).__name__})")
    return max(*args)
def clamp (*args):
    if len(args) != 3: luauberror("math.clamp() takes only three arguments")
    if not type(args[0]) in (float, int) or not type(args[1]) in (float, int) or not type(args[2]) in (float, int): luauberror(f"math.random() takes numbers, not {type(args[0]).__name__}, {type(args[1]).__name__} and {type(args[2]).__name__}")
    return mmin(mmax(args[0], args[2]), args[1])
def atan2 (*args):
    if len(args) != 2: luauberror("math.atan2() takes only two arguments")
    if not type(args[0]) in (float, int) or not type(args[1]) in (float, int): luauberror(f"math.atan2() takes numbers, not {type(args[0]).__name__} and {type(args[1]).__name__}")
    if args[1] == 0: return 90 * msign(args[0])
    else: return atan(args[0] / args[1])
def mexp (*args):
    if len(args) != 1: luauberror("math.exp() takes only one argument")
    if type(args[0]) not in (float, int): luauberror(f"math.exp() takes numbers, not {type(args[0]).__name__}")
    return mpow(math.e, args[0])
def mlog (*args):
    if len(args) == 1:
        if not type(args[0]) in (float, int): luauberror(f"math.log() takes numbers, not {type(args[0].__name__)}")
        return math.log(args[0])
    elif len(args) == 2:
        if not type(args[0]) in (float, int) or not type(args[1]) in (float, int): luauberror(f"math.log() takes numbers, not {type(args[0]).__name__} and {type(args[1]).__name__}")
        try:
            return math.log(args[0], args[1])
        except ValueError:
            luaubwarn("math.log() received invalid arguments (base=0, x=1, etc.), returned 0")
            return 0
    else:
        luauberror("math.log() takes 1 or 2 arguments")
def mlog10 (*args):
    if len(args) != 1: luauberror("math.log10() takes only one argument")
    if type(args[0]) not in (float, int): luauberror(f"math.log10() takes numbers, not {type(args[0]).__name__}")
    try:
        return math.log(args[0], 10)
    except ValueError:
        luaubwarn("math.log10() received invalid argument (x=1, etc.), returned 0")
        return 0
def mfrexp (*args):
    if len(args) != 1: luauberror("math.frexp() takes only one argument")
    if type(args[0]) not in (float, int): luauberror(f"math.frexp() takes numbers, not {type(args[0]).__name__}")
    return math.frexp(args[0])
def mldexp (*args):
    if len(args) != 2: luauberror("math.ldexp() takes only two arguments")
    if not type(args[0]) in (float, int) or not type(args[1]) in (float, int): luauberror(f"math.ldexp() takes numbers, not {type(args[0]).__name__} and {type(args[1]).__name__}")
    return args[0] * (2 ** args[1])
def mlerp (*args):
    if len(args) != 3: luauberror("math.lerp() takes only three arguments")
    if not type(args[0]) in (float, int) or not type(args[1]) in (float, int) or not type(args[2]) in (float, int): luauberror(f"math.lerp() takes numbers, not {type(args[0]).__name__}, {type(args[1]).__name__} and {type(args[2]).__name__}")
    return args[0] + ((args[1] - args[0]) * args[2])
noisekperlinbase = (151, 160, 137, 91, 90, 15, 131, 13, 201, 95, 96, 53, 194, 233, 7, 225,140, 36, 103, 30, 69, 142, 8, 99, 37, 240, 21, 10, 23, 190, 6, 148,247, 120, 234, 75, 0, 26, 197, 62, 94, 252, 219, 203, 117, 35, 11, 32,57, 177, 33, 88, 237, 149, 56, 87, 174, 20, 125, 136, 171, 168, 68, 175,74, 165, 71, 134, 139, 48, 27, 166, 77, 146, 158, 231, 83, 111, 229, 122,60, 211, 133, 230, 220, 105, 92, 41, 55, 46, 245, 40, 244, 102, 143, 54,65, 25, 63, 161, 1, 216, 80, 73, 209, 76, 132, 187, 208, 89, 18, 169,200, 196, 135, 130, 116, 188, 159, 86, 164, 100, 109, 198, 173, 186, 3, 64,52, 217, 226, 250, 124, 123, 5, 202, 38, 147, 118, 126, 255, 82, 85, 212,207, 206, 59, 227, 47, 16, 58, 17, 182, 189, 28, 42, 223, 183, 170, 213,119, 248, 152, 2, 44, 154, 163, 70, 221, 153, 101, 155, 167, 43, 172, 9,129, 22, 39, 253, 19, 98, 108, 110, 79, 113, 224, 232, 178, 185, 112, 104,218, 246, 97, 228, 251, 34, 242, 193, 238, 210, 144, 12, 191, 179, 162, 241,81, 51, 145, 235, 249, 14, 239, 107, 49, 192, 214, 31, 181, 199, 106, 157,184, 84, 204, 176, 115, 121, 50, 45, 127, 4, 150, 254, 138, 236, 205, 93,222, 114, 67, 29, 24, 72, 243, 141, 128, 195, 78, 66, 215, 61, 156, 180)*2
def noisefade (x): return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)
def noisegrad (hash, x, y, z):
    h = hash & 15
    u = x if h < 8 else y
    v = y if h < 4 else (x if (h == 12 or h == 14) else z)
    return (u if (h & 1) == 0 else -u) + (v if (h & 2) == 0 else -v)
def mnoise (*args):
    args = [*args]
    if len(args) not in (1, 2, 3): luauberror("math.noise() accepts only 1, 2 or 3 arguments")
    if len(args) == 1: args.extend([0, 0])
    elif len(args) == 2: args.append(0)
    if not type(args[0]) in (float, int) or not type(args[1]) in (float, int) or not type(args[2]) in (float, int): luauberror(f"math.noise() takes numbers, not {type(args[0]).__name__}, {type(args[1]).__name__} and {type(args[2]).__name__}")
    x, y, z = args[0], args[1], args[2]

    xi = mfloor(x)
    yi = mfloor(y)
    zi = mfloor(z)
    X = xi & 255
    Y = yi & 255
    Z = zi & 255
    xf = x - xi
    yf = y - yi
    zf = z - zi
    u = noisefade(xf)
    v = noisefade(yf)
    w = noisefade(zf)
    A = noisekperlinbase[X] + Y
    AA = noisekperlinbase[A] + Z
    AB = noisekperlinbase[A+1] + Z
    B = noisekperlinbase[X+1] + Y
    BA = noisekperlinbase[B] + Z
    BB = noisekperlinbase[B+1] + Z
    x1 = mlerp(noisegrad(noisekperlinbase[AA], xf, yf, zf), noisegrad(noisekperlinbase[BA], xf-1.0, yf, zf), u)
    x2 = mlerp(noisegrad(noisekperlinbase[AB], xf, yf-1.0, zf), noisegrad(noisekperlinbase[BB], xf-1.0, yf-1.0, zf), u)
    y1 = mlerp(x1, x2, v)
    x3 = mlerp(noisegrad(noisekperlinbase[AA+1], xf, yf, zf - 1.0), noisegrad(noisekperlinbase[BA + 1], xf - 1.0, yf, zf-1.0), u)
    x4 = mlerp(noisegrad(noisekperlinbase[AB+1], xf, yf-1.0, zf-1.0), noisegrad(noisekperlinbase[BB+1], xf-1.0, yf-1.0, zf-1.0), u)
    y2 = mlerp(x3, x4, v)
    return mlerp(y1, y2, w)
def mmap (*args):
    if len(args) != 5: luauberror("math.map() takes only 5 arguments")
    if not type(args[0]) in (float, int) or not type(args[1]) in (float, int) or not type(args[2]) in (float, int) or not type(args[3]) in (float, int) or not type(args[4]) in (float, int): luauberror(f"math.map() takes numbers, not {type(args[0]).__name__}, {type(args[1]).__name__}, {type(args[2]).__name__}, {type(args[3]).__name__} and {type(args[4]).__name__}")

    try:
        return args[3] + (args[0]-args[1]) * (args[4]-args[3]) / (args[2]-args[1])
    except ZeroDivisionError:
        return math.nan
def mrandseed(*args):
    if len(args) != 1: luauberror("math.randomseed() takes 1 argument")
    if type(args[0]) not in (int, float): luauberror(f"math.randomseed() takes a number, not {type(args[0]).__name__}")
    rng.seed(int(args[0]))

def gver (*args): return version

def evaluate (node, env):
    try:
        if isinstance(node, (str, int, float, list, dict, bool)):
            return node

        result = None
        if isinstance(node, string):
            result = node.value
        elif isinstance(node, number):
            if "." in node.value:
                result = float(node.value)
            else:
                result = int(node.value)
        elif isinstance(node, boolean):
            result = (node.value == "true")
        elif isinstance(node, nil):
            result = None
        elif isinstance(node, set):
            result = {}

            for element in node.contents:
                result[evaluate(element[0], env)] = evaluate(element[1], env)
        elif isinstance(node, varieable):
            result = env.getvar(node.name)

            if isinstance(result, empty):
                luauberror(f"{node.name} not defined")

        elif isinstance(node, Uexpression):
            if node.operator == "#":
                try:
                    result = len(evaluate(node.operand, env))
                except TypeError:
                    luauberror(f"Invalid operand for unary '#' operator (got {type(node.operand).__name__})")
            if node.operator == "not":
                result = not istruthy(evaluate(node.operand, env))
            elif node.operator == "-":
                if isinstance(node.operand, boolean):
                    result = not evaluate(node.operand, env)
                elif isinstance(node.operand, number):
                    result = -evaluate(node.operand, env)
                else:
                    luauberror(f"Invalid operand for unary '-' operator (got {type(node.operand).__name__})")

        elif isinstance(node, Bexpression):
            if node.operator == "^":
                l, r = evaluate(node.left, env), evaluate(node.right, env)
                if type(l) in (int, float) and type(r) in (int, float):
                    luauberror(f"Invalid operands for binary '^' operator (got {type(l).__name__} ^ {type(r).__name__})")

                result = l ** r
            elif node.operator == "-":
                l, r = evaluate(node.left, env), evaluate(node.right, env)
                if type(l) in (int, float) and type(r) in (int, float):
                    luauberror(f"Invalid operands for binary '-' operator (got {type(l).__name__} - {type(r).__name__})")

                result = l - r
            elif node.operator == "*":
                l, r = evaluate(node.left, env), evaluate(node.right, env)
                if type(l) in (int, float) and type(r) in (int, float):
                    luauberror(f"Invalid operands for binary '*' operator (got {type(l).__name__} * {type(r).__name__})")

                result = l * r
            elif node.operator == "/":
                l, r = evaluate(node.left, env), evaluate(node.right, env)
                if type(l) in (int, float) and type(r) in (int, float):
                    luauberror(f"Invalid operands for binary '/' operator (got {type(l).__name__} / {type(r).__name__})")

                if r == 0:
                    luauberror(f"Attempted to divide by 0")

                result = l / r
            elif node.operator == "//":
                l, r = evaluate(node.left, env), evaluate(node.right, env)
                if type(l) in (int, float) and type(r) in (int, float):
                    luauberror(f"Invalid operands for binary '//' operator (got {type(l).__name__} // {type(r).__name__})")

                if r == 0:
                    luauberror(f"Attempted to divide by 0")

                result = l // r
            elif node.operator == "%":
                l, r = evaluate(node.left, env), evaluate(node.right, env)
                if type(l) in (int, float) and type(r) in (int, float):
                    luauberror(f"Invalid operands for binary '%' operator (got {type(l).__name__} % {type(r).__name__})")

                if r == 0:
                    luauberror(f"Attempted to take modulo (%) by 0")

                result = l % r
            elif node.operator == "+":
                l, r = evaluate(node.left, env), evaluate(node.right, env)
                if (type(l) == str and type(r) == str) or (type(l) in (int, float) and type(r) in (int, float)):
                    luauberror(f"Invalid operands for binary '+' operator (got {type(l).__name__} + {type(r).__name__})\n\033[90mNOTE: Luau:B autocorrects '..' to '+' in the parser. String + string is perfectly legal.")

                result = l + r
            elif node.operator == "or":
                l = evaluate(node.left, env)
                if istruthy(l):
                    result = l
                else:
                    r = evaluate(node.right, env)
                    result = r
            elif node.operator == "and":
                l = evaluate(node.left, env)
                if istruthy(l):
                    r = evaluate(node.right, env)
                    result = r
                else:
                    result = l

        elif isinstance(node, IFexpression):
            condition = evaluate(node.condition, env)

            if istruthy(condition):
                result = evaluate(node.iftrue, env)
            else:
                result = evaluate(node.iffalse, env)

        elif isinstance(node, indexaccess):
            obj, index = evaluate(node.object, env), evaluate(node.index, env)

            if isinstance(obj, (int, float, str, bool)):
                luauberror(f"Invalid object for index access (got {type(obj).__name__})")


            result = obj.getchild(index)

        elif isinstance(node, memberaccess):
            obj, child = evaluate(node.object, env), evaluate(node.child, env)

            if isinstance(obj, (int, float, str)):
                luauberror(f"Invalid object for member access (got {type(obj).__name__})")

            result = obj.getchild(child)

        elif isinstance(node, ASTfunctioncall):
            funct = evaluate(node.function, env)
            args = [evaluate(arg, env) for arg in node.args]

            if isinstance(funct, function):
                pass #temporary
            elif callable(funct):
                result = funct(*args)
            else:
                luauberror(f"{type(funct).__name__} is not callable")

        if verbose: print(f"\033[90mevaluated {node} as {result}\033[0m")
        return result
    except RUNTIMEEXCEPTION as e:
        print(*e.args)
        sys.exit(1)


class nodetype: pass
class number (nodetype):
    def __init__ (self, n):
        self.value = n
class string (nodetype):
    def __init__ (self, s):
        self.value = s
class assignment (nodetype):
    def __init__ (self, type, name, contents):
        self.left = name
        self.right = contents
        self.type = type
class OR (nodetype):
    def __init__ (self, left, right):
        self.left = left
        self.right = right
class AND (nodetype):
    def __init__ (self, left, right):
        self.left = left
        self.right = right
class IFstatement (nodetype):
    def __init__ (self, condition, body, ifnot=[]):
        self.condition = condition
        self.body = body
        self.ifnot = ifnot
class Bexpression (nodetype):
    def __init__ (self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right
class Uexpression (nodetype):
    def __init__ (self, operator, operand):
        self.operator = operator
        self.operand = operand
class varieable (nodetype):
    def __init__ (self, name):
        self.name = name
class ASTfunctioncall (nodetype):
    def __init__ (self, name, args):
        self.function = name
        self.args = args
class ASTfunction (nodetype):
    def __init__ (self, args, body):
        self.args = args
        self.body = body
class RETURN (nodetype):
    def __init__ (self, value):
        self.value = value
class memberaccess (nodetype):
    def __init__ (self, obj, child):
        self.object = obj
        self.child = child
class boolean (nodetype):
    def __init__ (self, value):
        self.value = value
class nil (nodetype):
    pass
class set (nodetype):
    def __init__ (self, contents):
        self.contents = contents
class IFexpression (nodetype):
    def __init__ (self, condition, iftrue, iffalse=nil()):
        self.condition = condition
        self.iftrue = iftrue
        self.iffalse = iffalse
class VARARG (nodetype):
    pass
class indexaccess (nodetype):
    def __init__ (self, obj, index):
        self.object = obj
        self.index = index
class WHILE (nodetype):
    def __init__ (self, condition, body):
        self.condition = condition
        self.body = body
class REPEAT (nodetype):
    def __init__ (self, until, body):
        self.until = until
        self.body = body
class FORNUM (nodetype):
    def __init__ (self, var, start, end, body, step=number(1)):
        self.varieables = var
        self.start = start
        self.end = end
        self.body = body
        self.step = step
class FOREACH (nodetype):
    def __init__ (self, vars, iterators, body):
        self.varieables = vars
        self.iterators = iterators
        self.body = body
class BREAK (nodetype):
    pass
class CONTINUE (nodetype):
    pass

def visualiseAST (nodes):
    result = ""
    treesymbol = ["├", "─", "└", "\033[90m┊\033[0m"]
    depth = 0

    def self (nodes, selfdepth):
        nonlocal result

        for node in nodes:
            if isinstance(node, (nodetype, list)):
                if isinstance(node, (number, string, boolean)):
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} value: '{node.value}'\n"
                if isinstance(node, Bexpression):
                    nl = node.left
                    if isinstance(node.left, (nodetype, list)): nl = f"{type(node.left).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} left: '{nl}'\n"
                    self([node.left], selfdepth+1)
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} operator: '{node.operator}'\n"
                    nr = node.right
                    if isinstance(node.right, (nodetype, list)): nr = f"{type(node.right).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} right: '{nr}'\n"
                    self([node.right], selfdepth+1)
                if isinstance(node, assignment):
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} type: '{node.type}'\n"
                    nl = node.left
                    if isinstance(node.left, (nodetype, list)): nl = f"{type(node.left).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} left: '{nl}'\n"
                    self([node.left], selfdepth+1)
                    nr = node.right
                    if isinstance(node.right, (nodetype, list)): nr = f"{type(node.right).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} right: '{nr}'\n"
                    self([node.right], selfdepth+1)
                if isinstance(node, list):
                    for n in node:
                        nt = n
                        if isinstance(n, (nodetype, list)): nt = f"{type(nt).__name__}"
                        if node != [] and n == node[-1]:
                            result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} {nt}\n"
                        else:
                            result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} {nt}\n"
                        self([n], selfdepth+1)
                if isinstance(node, varieable):
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} name: '{node.name}'\n"
                if isinstance(node, ASTfunctioncall):
                    fun = node.function
                    if isinstance(node.function, (nodetype, list)): fun = f"{type(node.function).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} function: '{fun}'\n"
                    self([node.function], selfdepth+1)
                    args = node.args
                    if isinstance(node.args, (nodetype, list)): args = f"{type(node.args).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} args: '{args}'\n"
                    self([node.args], selfdepth+1)
                if isinstance(node, set):
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} contents: ''\n"
                    self([node.contents], selfdepth+1)
                if isinstance(node, Uexpression):
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} operator: '{node.operator}'\n"
                    opr = node.operand
                    if isinstance(node.operand, (nodetype, list)): opr = f"{type(node.operand).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} operand: '{opr}'\n"
                    self([node.operand], selfdepth+1)
                if isinstance(node, IFstatement):
                    cd = node.condition
                    if isinstance(node.condition, (nodetype, list)): cd = f"{type(node.condition).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} condition: '{cd}'\n"
                    self([node.condition], selfdepth+1)
                    bd = node.body
                    if isinstance(node.body, (nodetype, list)): bd = f"{type(node.body).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} body: '{bd}'\n"
                    self([node.body], selfdepth+1)
                    ifn = node.ifnot
                    if isinstance(node.ifnot, (nodetype, list)): ifn = f"{type(node.ifnot).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} ifnot: '{ifn}'\n"
                    self([node.ifnot], selfdepth+1)
                if isinstance(node, IFexpression):
                    cd = node.condition
                    if isinstance(node.condition, (nodetype, list)): cd = f"{type(node.condition).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} condition: '{cd}'\n"
                    self([node.condition], selfdepth+1)
                    it = node.iftrue
                    if isinstance(node.iftrue, (nodetype, list)): it = f"{type(node.iftrue).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} iftrue: '{it}'\n"
                    self([node.iftrue], selfdepth+1)
                    ifs = node.iffalse
                    if isinstance(node.iffalse, (nodetype, list)): ifs = f"{type(node.iffalse).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} iffalse: '{ifs}'\n"
                    self([node.iffalse], selfdepth+1)
                if isinstance(node, ASTfunction):
                    args = node.args
                    if isinstance(node.args, (nodetype, list)): args = f"{type(node.args).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} arguments: '{args}'\n"
                    self([node.args], selfdepth+1)
                    bd = node.body
                    if isinstance(node.body, (nodetype, list)): bd = f"{type(node.body).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} body: '{bd}'\n"
                    self([node.body], selfdepth+1)
                if isinstance(node, RETURN):
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} value: 'list'\n"
                    self([node.value], selfdepth+1)
                if isinstance(node, memberaccess):
                    obj = node.object
                    if isinstance(node.object, (nodetype, list)): obj = f"{type(node.object).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} object: '{obj}'\n"
                    self([node.object], selfdepth+1)
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} child: '{node.child}'\n"
                    self([node.child], selfdepth+1)
                if isinstance(node, indexaccess):
                    obj = node.object
                    if isinstance(node.object, (nodetype, list)): obj = f"{type(node.object).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} object: '{obj}'\n"
                    self([node.object], selfdepth+1)
                    ind = node.index
                    if isinstance(node.index, (nodetype, list)): ind = f"{type(node.index).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} index: '{ind}'\n"
                    self([node.index], selfdepth+1)
                if isinstance(node, WHILE):
                    cd = node.condition
                    if isinstance(node.condition, (nodetype, list)): cd = f"{type(node.condition).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} condition: '{cd}'\n"
                    self([node.condition], selfdepth+1)
                    bd = node.body
                    if isinstance(node.body, (nodetype, list)): bd = f"{type(node.body).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} body: '{bd}'\n"
                    self([node.body], selfdepth+1)
                if isinstance(node, REPEAT):
                    utl = node.until
                    if isinstance(node.until, (nodetype, list)): utl = f"{type(node.until).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} until: '{utl}'\n"
                    self([node.until], selfdepth+1)
                    bd = node.body
                    if isinstance(node.body, (nodetype, list)): bd = f"{type(node.body).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} body: '{bd}'\n"
                    self([node.body], selfdepth+1)
                if isinstance(node, FORNUM):
                    vars = node.varieables
                    if isinstance(node.varieables, (nodetype, list)): vars = f"{type(node.varieables).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} variables: '{vars}'\n"
                    self([node.varieables], selfdepth+1)
                    stt = node.start
                    if isinstance(node.start, (nodetype, list)): stt = f"{type(node.start).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} start: '{stt}'\n"
                    self([node.start], selfdepth+1)
                    ed = node.end
                    if isinstance(node.end, (nodetype, list)): ed = f"{type(node.end).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} end: '{ed}'\n"
                    self([node.end], selfdepth+1)
                    bd = node.body
                    if isinstance(node.body, (nodetype, list)): bd = f"{type(node.body).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} body: '{bd}'\n"
                    self([node.body], selfdepth+1)
                    stp = node.body
                    if isinstance(node.step, (nodetype, list)): stp = f"{type(node.step).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} step: '{stp}'\n"
                    self([node.step], selfdepth+1)
                if isinstance(node, FOREACH):
                    vars = node.varieables
                    if isinstance(node.varieables, (nodetype, list)): vars = f"{type(node.varieables).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} variables: '{vars}'\n"
                    self([node.varieables], selfdepth+1)
                    itr = node.iterators
                    if isinstance(node.iterators, (nodetype, list)): itr = f"{type(node.iterators).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[0]}{treesymbol[1]} iterators: '{itr}'\n"
                    self([node.iterators], selfdepth+1)
                    bd = node.body
                    if isinstance(node.body, (nodetype, list)): bd = f"{type(node.body).__name__}"
                    result += "   " + (treesymbol[3]*(selfdepth-1)) + f"{treesymbol[2]}{treesymbol[1]} body: '{bd}'\n"
                    self([node.body], selfdepth+1)

    for node in nodes:
        result += f"{type(node).__name__}\n"
        self([node], 1)

    return result
def parser (tokens, where=0, mainparser=False):
    result = [] # fun fact: this is called AST (abstract syntax tree)

    if tokens is None or len(tokens) == 0:
        print(f"\033[33mWARNING:\033[0m Parser returned (and recieved) nothing/empty list\n\033[90m{script}\033[0m")
        return

    def parseexpression (tokens, where, primary=False):
        while where < len(tokens): #ignorethisloopkthx
            token = tokens[where]
            tokentype, tokenvalue, tokenline = token[0], token[1], token[2]

            treturn = (None, None)
            if tokentype == "string":
                if len(tokens) > where+2:
                    if tokens[where+1][1] in ["..", "+"] and tokens[where+1][0] == "operator":
                        right, nw = parseexpression(tokens, where+2)
                        return Bexpression(string(tokenvalue), "+", right), nw
                treturn = string(tokenvalue), where+1
            elif tokentype == "bool":
                treturn = boolean(tokenvalue), where+1
            elif tokentype == "nil":
                treturn = nil(), where+1
            elif tokentype == "number":
                num = tokenvalue
                add = 1
                if len(tokens) > where + 2:
                    if tokens[where+1] == ["symbol", "."] and tokens[where+2][0] == "number":
                        num = f"{num}.{tokens[where+2][1]}"
                        add = 3
                treturn = number(num), where + add
            elif tokentype == "identifier":
                treturn = varieable(tokenvalue), where+1

            elif token[:2] == ["symbol", "("]:
                node, nw = parseexpression(tokens, where+1)

                if not nw < len(tokens) or tokens[nw][:2] != ["symbol", ")"]:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nUnterminated parenthesis (or invalid contents)\n\033[90m{script}, line {tokenline}\033[0m")
                    sys.exit(1)
                if nw == where + 2:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nEmpty parenthesis\n\033[90m{script}, line {tokenline}\033[0m")
                    sys.exit(1)

                treturn = node, nw+1

            elif token[:2] == ["symbol", "{"]:
                x, index = 1, 1
                expectingassignment, expectingargument = None, True
                computedkey, cvalue = False, None
                pastequalsign = False
                currentset = []
                while len(tokens) > where+x:
                    if expectingargument and not pastequalsign and not tokens[where+x][:2] in [["symbol", "["], ["symbol", "]"], ["operator", "="]] and not computedkey:

                        if tokens[where+x][0] == "symbol":
                            if len(currentset) == 0 and tokens[where+x][:2] == ["symbol", "}"]:
                                break
                            elif tokens[where+x][:2] == ["symbol", "}"]:
                                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected '}}' to close a set (table), got ','\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                                sys.exit(1)

                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument in a list, got {tokens[where+x][1]}\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)

                        if len(tokens) > where+x+1 and tokens[where+x][0] == "identifier" and tokens[where+x+1][:2] == ["operator", "="]:
                            if expectingargument == False:
                                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nDidnt expect argument in a list, got {tokens[where+x][1]}\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                                sys.exit(1)
                            expectingassignment = tokens[where+x][1]
                            x += 1
                            continue

                        context, nw = parseexpression(tokens, where+x)
                        currentset.append([index, context])
                        x = nw - where
                        expectingargument = False
                        expectingassignment = None
                        index += 1
                        continue

                    if tokens[where+x][:2] == ["symbol", ","]:
                        expectingargument = True
                        x += 1
                        continue

                    if pastequalsign:
                        context, nw = parseexpression(tokens, where+x)
                        x = nw - where
                        if not cvalue is None: currentset.append([cvalue, context])
                        else: currentset.append([string(expectingassignment), context])
                        expectingargument = False
                        cvalue = None
                        expectingassignment = None
                        pastequalsign = False
                        continue

                    if tokens[where+x][0] == "identifier" and not computedkey:
                        if expectingargument == False:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nDidnt expect argument in a list, got {tokens[where+x][1]}\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)
                        expectingassignment = tokens[where+x][1]
                        x += 1
                        continue
                    if tokens[where+x][:2] == ["operator", "="]:
                        if expectingassignment is None and cvalue is None:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nDidnt expect a named field, got '='\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)
                        x += 1
                        pastequalsign = True
                        continue

                    if tokens[where+x][:2] == ["symbol", "]"]:
                        x += 1
                        computedkey = False
                        continue
                    if computedkey:
                        if not cvalue is None:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nUnterminated/malformed computed key for a named field\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)
                        cvalue, nw = parseexpression(tokens, where+x)
                        x = nw - where
                        if not len(tokens) > where+x+1 or (tokens[where+x][:2] != ["symbol", "]"] or tokens[where+x+1][:2] != ["operator", "="]):
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nUnterminated/malformed computed key for a named field\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)
                        continue
                    if tokens[where+x][:2] == ["symbol", "["]:
                        if not expectingargument:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nDidnt expect an argument, got '['\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)
                        computedkey = True
                        cvalue = None
                        x += 1
                        continue

                    if tokens[where+x][:2] == ["symbol", "}"]:
                        if expectingargument and len(currentset) != 0:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected '}}' to close a set (table), got ','\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)
                        break

                if not len(tokens) > where+x or not tokens[where+x][:2] == ["symbol", "}"]:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nUnterminated set (table)\n\033[90m{script}\033[0m")
                    sys.exit(1)

                treturn = set(currentset), where+x+1

            elif len(tokens) > where+1 and token[:2] == ["keyword", "function"] and tokens[where+1][:2] == ["symbol", "("]:
                x = 2
                expectingargument = True
                arguments = []
                while len(tokens) > where+x:
                    if tokens[where+x][:2] == ["symbol", ","]:
                        if expectingargument:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ','\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)
                        expectingargument = True
                        x += 1
                        continue

                    if tokens[where+x][:2] == ["symbol", ")"]:
                        if expectingargument and x != 2:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ')'\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)
                        x += 1
                        break

                    if expectingargument:
                        if tokens[where+x][0] == "identifier":
                            arguments.append(varieable(tokens[where+x][1]))
                            expectingargument = False
                            x += 1
                            continue
                        elif tokens[where+x][:2] == ["operator", "..."]:
                            arguments.append(VARARG())
                            expectingargument = False
                            x += 1
                            continue
                        else:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nInvalid argument for a function\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)
                    else:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nDidnt expect an argument\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)

                if not len(tokens) > where+x:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nMissing ')'\n\033[90m{script}, line {tokenline}\033[0m")
                    sys.exit(1)

                body = []
                while len(tokens) > where+x:
                    if tokens[where+x][:2] == ["keyword", "end"]:
                        break

                    statement, nw = parser(tokens, where+x)
                    x = nw - where
                    body.append(statement)

                if not len(tokens) > where+x:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'end' to close the function\n\033[90m{script}, line {tokenline}\033[0m")
                    sys.exit(1)

                treturn = ASTfunction(arguments, body), where+x+1

            elif token[:2] == ["keyword", "if"]:
                condition, nw = parseexpression(tokens, where+1)

                if not len(tokens) > nw or tokens[nw][:2] != ["keyword", "then"]:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'then' to close the if expression\n\033[90m{script}, line {tokens[nw][2]}\033[0m")
                    sys.exit(1)

                iftrue, nw = parseexpression(tokens, nw+1)

                if len(tokens) > nw+1 and tokens[nw] == ["keyword", "else"]:
                    iffalse, nw = parseexpression(tokens, nw+1)

                    treturn = IFexpression(condition, iftrue, iffalse), nw
                else:
                    treturn = IFexpression(condition, iftrue), nw

            elif tokentype in ["operator", "keyword"] and tokenvalue in ["#", "-", "not"]:
                if token != ["operator", "-"]:
                    if len(tokens) > where+1:
                        arg, nw = parseexpression(tokens, where+1, (token[:2] == ["operator", "#"]))
                        treturn = Uexpression(tokenvalue, arg), nw
                    else:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nGot unary operator '{tokenvalue}', but no operand\n\033[90m{script}, line {tokens[where][2]}\033[0m")
                        sys.exit(1)
                else:
                    if where == 0 or not tokens[where-1][1] in ["or", "and", "==", "~=", "<", ">", "<=", ">=", "+", "-", "*", "/", "//", "%", "^", "#", "not"]:
                        if len(tokens) > where+1:
                            arg, nw = parseexpression(tokens, where+1)
                            treturn = Uexpression(tokenvalue, arg), nw
                        else:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nGot unary operator '{tokenvalue}', but no operand\n\033[90m{script}, line {tokens[where][2]}\033[0m")
                            sys.exit(1)

            elif token[:2] == ["operator", "..."]:
                treturn = VARARG(), where+1

            if treturn != (None, None):
                node, nw = treturn[0], treturn[1]

                x = nw - where
                while len(tokens) > where+x:
                    if tokens[where+x][:2] == ["symbol", "."]:
                        if len(tokens) > where+x+1 and tokens[where+x+1][0] == "identifier":
                            node, nw = memberaccess(node, tokens[where+x+1][1]), where+x+2
                            x += 2
                            continue
                        else:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nInvalid child for member access (paths)\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)

                    if tokens[where+x][:2] == ["symbol", "["]:
                        if len(tokens) > where+x+1:
                            index, nnw = parseexpression(tokens, where+x+1)

                            if not len(tokens) > nnw or tokens[nnw][:2] != ["symbol", "]"]:
                                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected ']' to close member access (paths) or index access\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                                sys.exit(1)

                            node, nw = indexaccess(node, index), nnw+1
                            x = nw - where
                            continue

                    if tokens[where+x][:2] == ["symbol", "("]:
                        y = 1
                        expectingargument = True
                        args = []
                        while len(tokens) > where+x+y:
                            if tokens[where+x+y][:2] == ["symbol", ","]:
                                if expectingargument:
                                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ','\n\033[90m{script}, line {tokens[where+x+y][2]}\033[0m")
                                    sys.exit(1)
                                expectingargument = True
                                y += 1
                                continue

                            if tokens[where+x+y][:2] == ["symbol", ")"]:
                                if expectingargument and y != 1:
                                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ')'\n\033[90m{script}, line {tokens[where+x+y][2]}\033[0m")
                                    sys.exit(1)
                                break

                            if expectingargument:
                                arg, nnw = parseexpression(tokens, where+x+y)
                                y = nnw-where-x
                                args.append(arg)
                                expectingargument = False
                                continue
                            else:
                                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                                sys.exit(1)

                        if not len(tokens) > where+x+y:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected ')' to close function call\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)

                        node, nw = ASTfunctioncall(node, args), where+x+y+1
                        x = nw - where
                        continue

                    if tokens[where+x][:2] == ["symbol", ":"]:
                        if len(tokens) > where+x+2 and tokens[where+x+1][0] == "identifier" and tokens[where+x+2][:2] == ["symbol", "("]:
                            self, action = node, tokens[where+x+1][1]

                            y = 3
                            expectingargument = True
                            args = []
                            while where+x+y < len(tokens):
                                if tokens[where+x+y][:2] == ["symbol", ","]:
                                    if expectingargument:
                                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ','\n\033[90m{script}, line {tokens[where+x+y][2]}\033[0m")
                                        sys.exit(1)
                                    expectingargument = True
                                    y += 1
                                    continue

                                if tokens[where+x+y][:2] == ["symbol", ")"]:
                                    if expectingargument and y != 3:
                                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ')'\n\033[90m{script}, line {tokens[where+x+y][2]}\033[0m")
                                        sys.exit(1)
                                    break

                                if expectingargument:
                                    arg, nnw = parseexpression(tokens, where+x+y)
                                    y = nnw-where-x
                                    args.append(arg)
                                    expectingargument = False
                                    continue
                                else:
                                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                                    sys.exit(1)

                            if not len(tokens) > where+x+y:
                                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected ')' to close method call (function calls in the form of 'object:dosomething(...)')\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                                sys.exit(1)

                            node, nw = ASTfunctioncall(memberaccess(node, action), [evaluate(node), *args]), where+x+y+1
                            x = nw - where
                            continue
                        else:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected method call (function calls in the form of 'object:dosomething(...)')\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)

                    break

                if primary: return node, nw

                operatorlevels = [["or"], ["and"], ["==", "~=", "<", ">", "<=", ">="], ["+", "-"], ["*", "/", "//", "%"], ["^"]]
                operatorlevels.reverse()

                x, expectingvalue = nw - where, False
                toparse = [node]
                while where+x < len(tokens):
                    if tokens[where+x][0] in ["keyword", "operator"] and tokens[where+x][1] in ["or", "and", "==", "~=", "<", ">", "<=", ">=", "+", "-", "*", "/", "//", "%", "^", ".."]:
                        if expectingvalue:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected a value, got an operator ({tokens[where+x][1]})\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)

                        expectingvalue = True
                        toparse.append(tokens[where+x][1])
                        x += 1
                        continue

                    if not expectingvalue:
                        break

                    value, nw = parseexpression(tokens, where+x)
                    x = nw - where
                    toparse.append(value)
                    expectingvalue = False
                if x == 0:
                    return treturn

                x = len(toparse)-2
                while x > 0:
                    arg = toparse[x]

                    if isinstance(arg, str) and arg == "^":
                        group = [toparse[x-1], arg, toparse[x+1]]
                        toparse[x-1:x+2] = [group]
                    x -= 1
                for level in operatorlevels[1:]:
                    x = 1
                    while x < len(toparse) - 1:
                        arg = toparse[x]

                        if arg == "..": arg = "+"

                        if isinstance(arg, str) and arg in level:
                            group = [toparse[x-1], arg, toparse[x+1]]
                            toparse[x-1:x+2] = [group]
                        else:
                            x += 2

                def forexpressioningrouplist (grouplist):
                    if isinstance(grouplist, list):
                        if len(grouplist) == 1:
                            return forexpressioningrouplist(grouplist[0])
                        elif len(grouplist) == 3:
                            return Bexpression(forexpressioningrouplist(grouplist[0]), grouplist[1], forexpressioningrouplist(grouplist[2]))
                    else:
                        return grouplist
                return forexpressioningrouplist(toparse), nw


            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nUnknown token type '{tokentype}' value '{tokenvalue}' (parsing as expression)\n\033[90m{script}, line {tokens[where][2]}\033[0m")
            sys.exit(1)

    while where < len(tokens): #ignorethislooptookthx
        token = tokens[where]
        tokentype, tokenvalue, tokenline = token[0], token[1], token[2]
        treturn = (None, None)

        if len(tokens) > where+3 and token[:2] == ["keyword", "local"] and tokens[where+1][:2] == ["keyword", "function"] and tokens[where+3][:2] == ["symbol", "("]:
            name = tokens[where+2][1]

            x = 4
            expectingargument = True
            arguments = []
            while len(tokens) > where+x:
                if tokens[where+x][:2] == ["symbol", ","]:
                    if expectingargument:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ','\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)
                    expectingargument = True
                    x += 1
                    continue

                if tokens[where+x][:2] == ["symbol", ")"]:
                    if expectingargument and x != 4:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ')'\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)
                    x += 1
                    break

                if expectingargument:
                    if tokens[where+x][0] == "identifier":
                        arguments.append(varieable(tokens[where+x][1]))
                        x += 1
                        expectingargument = False
                        continue
                    elif tokens[where+x][:2] == ["operator", "..."]:
                        arguments.append(VARARG())
                        x += 1
                        expectingargument = False
                        continue
                    else:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nInvalid argument\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)
                else:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nDidnt expect an argument\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                    sys.exit(1)

                if not len(tokens) > where+x:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nUnterminated parenthesis\n\033[90m{script}, line {tokens[where+3][2]}\033[0m")
                    sys.exit(1)

            body = []
            while len(tokens) > where+x:
                if tokens[where+x][:2] == ["keyword", "end"]:
                    break

                statement, nw = parser(tokens, where+x)
                x = nw - where
                body.append(statement)

            if not len(tokens) > where+x:
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'end' to close the function\n\033[90m{script}, line {linenumber}\033[0m")
                sys.exit(1)

            treturn = assignment("local", [varieable(name)], [ASTfunction(arguments, body)]), where+x+1

        elif token[:2] == ["keyword", "local"]:
            x = 1
            left = []
            expectingargument = True
            newwhere = 0
            while where+x < len(tokens):
                if expectingargument and tokens[where+x][:2] == ["operator", "="]:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected an argument while assigning a value (on the left side)\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                    sys.exit(1)

                if tokens[where+x][:2] == ["operator", "="]:
                    break

                if tokens[where+x][:2] == ["symbol", ","]:
                    if expectingargument:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected an argument while assigning a value (on the left side)\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)
                    x += 1
                    expectingargument = True
                    continue

                if expectingargument:
                    arg, nw = parseexpression(tokens, where+x)
                    newwhere = nw
                    left.append(arg)
                    x = nw-where
                    expectingargument = False
                    continue

                if not expectingargument:
                    break

            right = []
            expectingargument = True
            x = 1
            nnewwhere = newwhere
            while newwhere+x < len(tokens):
                if tokens[newwhere+x][:2] == ["operator", "="] and expectingargument:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected an argument while assigning a value (on the right side)\n\033[90m{script}, line {tokens[newwhere+x][2]}\033[0m")
                    sys.exit(1)

                if tokens[newwhere+x][:2] == ["symbol", ","]:
                    if expectingargument:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected an argument while assigning a value (on the right side)\n\033[90m{script}, line {tokens[newwhere+x][2]}\033[0m")
                        sys.exit(1)
                    x += 1
                    expectingargument = True
                    continue

                if expectingargument:
                    arg, nw = parseexpression(tokens, newwhere+x)
                    nnewwhere = nw
                    right.append(arg)
                    x = nw-newwhere
                    expectingargument = False
                    continue

                if not expectingargument:
                    break

            treturn = assignment("local", left, right), nnewwhere
        elif tokentype == "identifier":
            if tokentype == "identifier": #ignorethisifstatementkthx
                isassignment = False
                x = 0
                expectingargument = True
                while where+x < len(tokens):
                    if tokens[where+x][:2] == ["operator", "="]:
                        isassignment = True
                        break
                    if tokens[where+x][:2] == ["symbol", ","]:
                        if expectingargument:
                            break
                        expectingargument = True
                        x += 1
                        continue

                    if not expectingargument and not tokens[where+x][0] in ["identifier", "number", "string"] and not tokens[where+x][:2] in [["symbol", "."], ["symbol", "["], ["symbol", "]"], ["symbol", "("], ["symbol", ")"]]:
                        break
                    else:
                        x += 1
                        expectingargument = False

                if isassignment:
                    x = 0
                    expectingargument = True
                    left = []
                    newwhere = 0
                    while len(tokens) > where+x:
                        if tokens[where+x][:2] == ["operator", "="]:
                            if expectingargument:
                                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected an argument while assigning a value (on the left side)\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                                sys.exit(1)
                            break

                        if tokens[where+x][:2] == ["symbol", ","]:
                            if expectingargument:
                                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected an argument while assigning a value (on the left side)\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                                sys.exit(1)
                            x += 1
                            expectingargument = True
                            continue

                        if expectingargument:
                            arg, nw = parseexpression(tokens, where+x)
                            newwhere = nw
                            left.append(arg)
                            x = nw-where
                            expectingargument = False
                            continue

                        if not expectingargument:
                            break

                    right = []
                    expectingargument = True
                    x = 1
                    nnewwhere = newwhere
                    while newwhere+x < len(tokens):
                        if tokens[newwhere+x][:2] == ["operator", "="] and expectingargument:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected an argument while assigning a value (on the right side)\n\033[90m{script}, line {tokens[newwhere+x][2]}\033[0m")
                            sys.exit(1)

                        if tokens[newwhere+x][:2] == ["symbol", ","]:
                            if expectingargument:
                                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected an argument while assigning a value (on the right side)\n\033[90m{script}, line {tokens[newwhere+x][2]}\033[0m")
                                sys.exit(1)
                            x += 1
                            expectingargument = True
                            continue

                        if expectingargument:
                            arg, nw = parseexpression(tokens, newwhere+x)
                            nnewwhere = nw
                            right.append(arg)
                            x = nw-newwhere
                            expectingargument = False
                            continue

                        if not expectingargument:
                            break

                    treturn = assignment("global", left, right), nnewwhere

        elif token[:2] == ["keyword", "if"]:
            condition, nw = parseexpression(tokens, where+1)

            if len(tokens) > nw and tokens[nw][:2] != ["keyword", "then"]:
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'then' to close the condition for the if statement\n\033[90m{script}, line {tokenline}\033[0m")
                sys.exit(1)

            body = []
            x = 1
            while len(tokens) > nw+x:
                if tokens[nw+x][0] == "keyword" and tokens[nw+x][1] in ["end", "elseif", "else"]:
                    break

                statement, nnw = parser(tokens, nw+x)
                x = nnw-nw
                body.append(statement)

            if not len(tokens) > nw+x:
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'end' to close the if statement\n\033[90m{script}, line {tokenline}\033[0m")
                sys.exit(1)

            cif = IFstatement(condition, body, [])
            rif = cif

            if tokens[nw+x][0] == "keyword" and tokens[nw+x][1] in ["else", "elseif"]:
                hadelse = False
                depth = 0
                while nw+x < len(tokens):
                    elseifcondition = None
                    depth += 1
                    y = 1

                    if tokens[nw+x][:2] == ["keyword", "elseif"]:
                        if len(tokens) > nw+x+1:
                            elseifcondition, ny = parseexpression(tokens, nw+x+1)

                            if not len(tokens) > ny or tokens[ny][:2] != ["keyword", "then"]:
                                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'then' to close the elseif condition\n\033[90m{script}, line {tokens[nw+x][2]}\033[0m")
                                sys.exit(1)

                            y = ny-nw-x+1
                        else:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected a condition for elseif\n\033[90m{script}, line {tokens[nw+x][2]}\033[0m")
                            sys.exit(1)
                    elif tokens[nw+x][:2] == ["keyword", "else"]:
                        if hadelse:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nMultiple 'else' keywords for the if statement. Consider using 'elseif'\n\033[90m{script}, line {tokens[nw+x]}\033[0m")
                            sys.exit(1)
                        hadelse = True

                    elif tokens[nw+x][:2] == ["keyword", "end"]:
                        break

                    else:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'end' to close the if statement\n\033[90m{script}, line {tokens[nw+x][2]}\033[0m")
                        sys.exit(1)

                    elsebody = []
                    while nw+x+y < len(tokens):
                        if tokens[nw+x+y][0] == "keyword" and tokens[nw+x+y][1] in ["end", "elseif", "else"]:
                            break

                        statement, nnw = parser(tokens, nw+x+y)
                        y = nnw-nw-x
                        elsebody.append(statement)

                    if not nw+x+y < len(tokens):
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'end' to close the if statement\n\033[90m{script}, line {tokens[nw+x][2]}\033[0m")
                        sys.exit(1)

                    if not elseifcondition is None:
                        cif.ifnot = IFstatement(elseifcondition, elsebody, [])
                        cif = cif.ifnot
                    else:
                        cif.ifnot = elsebody
                        x += y
                        break

                    x += y

            treturn = rif, nw+x+1

        elif token[:2] == ["keyword", "while"]:
            if not len(tokens) > where+1:
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected condition in a while loop\n\033[90m{script}, line {tokenline}\033[0m")
                sys.exit(1)

            condition, nw = parseexpression(tokens, where+1)

            if not len(tokens) > nw and tokens[nw] != ["keyword", "do"]:
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'do' to close the condition (while loop)\n\033[90m{script}, line {tokens[nw]}\033[0m")
                sys.exit(1)

            x = 1
            body = []
            while len(tokens) > nw+x:
                if tokens[nw+x][:2] == ["keyword", "end"]:
                    break

                statement, nnw = parser(tokens, nw+x)
                x = nnw-nw
                body.append(statement)

            if not len(tokens) > nw+x:
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'end' to close the while loop\n\033[90m{script}, line {tokenline}\033[0m")
                sys.exit(1)

            treturn = WHILE(condition, body), nw+x+1

        elif token[:2] == ["keyword", "repeat"]:
            x = 1
            body = []
            while len(tokens) > where+x:
                if tokens[where+x][:2] == ["keyword", "until"]:
                    break

                statement, nw = parser(tokens, where+x)
                x = nw - where
                body.append(statement)

            if not len(tokens) > where+x:
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'until' to close the repeat loop\n\033[90m{script}, line {tokenline}\033[0m")
                sys.exit(1)
            elif not len(tokens) > where+x+1:
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected a condition for 'until'\n\033[90m{script}, line {tokenline}\033[0m")
                sys.exit(1)

            until, nw = parseexpression(tokens, where+x+1)

            treturn = REPEAT(until, body), nw

        elif token[:2] == ["keyword", "for"]:
            x = 1
            expectingvar = True
            varieables = []
            ending = ""
            while len(tokens) > where+x:
                if tokens[where+x][:2] == ["symbol", ","]:
                    if expectingvar:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected variable, got ','\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)
                    expectingvar = True
                    x += 1
                    continue

                if tokens[where+x][:2] in [["keyword", "in"], ["operator", "="]]:
                    ending = tokens[where+x][1]
                    x += 1
                    break

                if expectingvar:
                    var, nw = parseexpression(tokens, where+x)

                    if not isinstance(var, varieable):
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected variable, got {type(var).__name__}\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)

                    x = nw - where
                    varieables.append(var)
                    expectingvar = False
                    continue
                else:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nDidnt expect a variable\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                    sys.exit(1)

            if ending == "":
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected either 'in' or '=' in the for loop\n\033[90m{script}, line {tokenline}\033[0m")
                sys.exit(1)

            elif ending == "=":
                args = []
                expectingargument = True
                while where+x < len(tokens):
                    if tokens[where+x][:2] == ["symbol", ","]:
                        if expectingargument:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ','\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)
                        x += 1
                        expectingargument = True
                        continue

                    if tokens[where+x][:2] == ["keyword", "do"]:
                        x += 1
                        break

                    if expectingargument:
                        arg, nw = parseexpression(tokens, where+x)
                        x = nw - where
                        args.append(arg)
                        expectingargument = False
                        continue
                    else:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nDidnt expect an argument\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)

                if len(args) not in [2, 3]:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 2 or 3 arguments (start, end, step (optional)), got {len(args)}\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                    sys.exit(1)

                step = number(1)
                if len(args) == 3: step = args[2]

                body = []
                while len(tokens) > where+x:
                    if tokens[where+x][:2] == ["keyword", "end"]:
                        break

                    statement, nw = parser(tokens, where+x)
                    body.append(statement)
                    x = nw - where

                if not len(tokens) > where+x:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'end' to close the for loop\n\033[90m{script}, line {tokenline}\033[0m")
                    sys.exit(1)

                treturn = FORNUM(varieables, args[0], args[1], body=body, step=step), where+x+1

            elif ending == "in":
                args = []
                expectingargument = True
                while where+x < len(tokens):
                    if tokens[where+x][:2] == ["symbol", ","]:
                        if expectingargument:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ','\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)
                        x += 1
                        expectingargument = True
                        continue

                    if tokens[where+x][:2] == ["keyword", "do"]:
                        x += 1
                        break

                    if expectingargument:
                        arg, nw = parseexpression(tokens, where+x)
                        x = nw - where
                        args.append(arg)
                        expectingargument = False
                        continue
                    else:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nDidnt expect an argument\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)

                if not len(tokens) > where+x:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'do' in the for loop\n\033[90m{script}, line {tokenline}\033[0m")
                    sys.exit(1)

                body = []
                while len(tokens) > where+x:
                    if tokens[where+x][:2] == ["keyword", "end"]:
                        break

                    statement, nw = parser(tokens, where+x)
                    body.append(statement)
                    x = nw - where

                if not len(tokens) > where+x:
                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected 'end' to close the for loop\n\033[90m{script}, line {tokenline}\033[0m")
                    sys.exit(1)

                treturn = FOREACH(varieables, args, body), where+x+1

        elif token[:2] == ["keyword", "return"]:
            x = 1
            expectingargument = True
            toreturn = []
            while len(tokens) > where+x:
                if tokens[where+x][:2] == ["symbol", ","]:
                    if expectingargument:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected an argument, got ','\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)
                    expectingargument = True
                    x += 1
                    continue

                if expectingargument:
                    if x == 1 and tokens[where+x][2] != tokenline and not tokens[where+x][0] in ["keyword"]:
                        toreturn = [nil()]
                        break

                    arg, nw = parseexpression(tokens, where+x)
                    x = nw-where
                    toreturn.append(arg)
                    expectingargument = False
                    continue
                else:
                    break

            if expectingargument and x != 1:
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected an argument, got ','\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                sys.exit(1)

            treturn = RETURN(toreturn), where+x

        elif token[:2] == ["keyword", "break"]:
            treturn = BREAK(), where+1

        elif token[:2] == ["keyword", "continue"]:
            treturn = CONTINUE(), where+1

        elif token[:2] == ["symbol", "("]:
            if not len(tokens) > where+1:
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nUnterminated parenthesis\n\033[90m{script}, line {tokenline}\033[0m")
                sys.exit(1)

            statement, nw = parseexpression(tokens, where+1)

            if not len(tokens) > nw or tokens[nw][:2] != ["symbol", ")"]:
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nUnterminated parenthesis (or invalid contents)\n\033[90m{script}, line {tokenline}\033[0m")
                sys.exit(1)

            treturn = statement, nw+1

        if treturn != (None, None) or tokentype == "identifier":
            if treturn == (None, None):
                treturn = (varieable(tokenvalue), where+1)

            node, nw = treturn[0], treturn[1]

            x = nw - where
            while len(tokens) > where+x:
                if tokens[where+x][:2] == ["symbol", "."]:
                    if len(tokens) > where+x+1 and tokens[where+x+1][0] == "identifier":
                        node, nw = memberaccess(node, tokens[where+x+1][1]), where+x+2
                        x += 2
                        continue
                    else:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nInvalid child for member access (paths)\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)

                if tokens[where+x][:2] == ["symbol", "["]:
                    if len(tokens) > where+x+1:
                        index, nnw = parseexpression(tokens, where+x+1)

                        if not len(tokens) > nnw or tokens[nnw][:2] != ["symbol", "]"]:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected ']' to close member access (paths) or index access\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)

                        node, nw = indexaccess(node, index), nnw+1
                        x = nw - where
                        continue

                if tokens[where+x][:2] == ["symbol", "("]:
                    y = 1
                    expectingargument = True
                    args = []
                    while len(tokens) > where+x+y:
                        if tokens[where+x+y][:2] == ["symbol", ","]:
                            if expectingargument:
                                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ','\n\033[90m{script}, line {tokens[where+x+y][2]}\033[0m")
                                sys.exit(1)
                            expectingargument = True
                            y += 1
                            continue

                        if tokens[where+x+y][:2] == ["symbol", ")"]:
                            if expectingargument and y != 1:
                                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ')'\n\033[90m{script}, line {tokens[where+x+y][2]}\033[0m")
                                sys.exit(1)
                            break

                        if expectingargument:
                            arg, nnw = parseexpression(tokens, where+x+y)
                            y = nnw-where-x
                            args.append(arg)
                            expectingargument = False
                            continue
                        else:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)

                    if not len(tokens) > where+x+y:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected ')' to close function call\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)

                    node, nw = ASTfunctioncall(node, args), where+x+y+1
                    x = nw - where
                    continue

                if tokens[where+x][:2] == ["symbol", ":"]:
                    if len(tokens) > where+x+2 and tokens[where+x+1][0] == "identifier" and tokens[where+x+2][:2] == ["symbol", "("]:
                        self, action = node, tokens[where+x+1][1]

                        y = 3
                        args = []
                        expectingargument = True
                        while where+x+y < len(tokens):
                            if tokens[where+x+y][:2] == ["symbol", ","]:
                                if expectingargument:
                                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ','\n\033[90m{script}, line {tokens[where+x+y][2]}\033[0m")
                                    sys.exit(1)
                                expectingargument = True
                                y += 1
                                continue

                            if tokens[where+x+y][:2] == ["symbol", ")"]:
                                if expectingargument and y != 3:
                                    print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument, got ')'\n\033[90m{script}, line {tokens[where+x+y][2]}\033[0m")
                                    sys.exit(1)
                                break

                            if expectingargument:
                                arg, nnw = parseexpression(tokens, where+x+y)
                                y = nnw-where-x
                                args.append(arg)
                                expectingargument = False
                                continue
                            else:
                                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected argument\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                                sys.exit(1)

                        if not len(tokens) > where+x+y:
                            print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected ')' to close method call (function calls in the form of 'object:dosomething(...)')\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                            sys.exit(1)

                        node, nw = ASTfunctioncall(memberaccess(node, action), [evaluate(node), *args]), where+x+y+1
                        x = nw - where
                        continue
                    else:
                        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected method call (function calls in the form of 'object:dosomething(...)')\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                        sys.exit(1)

                break

            if not isinstance(node, (RETURN, IFstatement, ASTfunctioncall, assignment, BREAK, CONTINUE, WHILE, REPEAT, FORNUM, FOREACH)): #thisexistssoicanctrl+fhere -- statementallowlist
                print(f"\033[1;31mFATAL:\033[0m Syntax Error\nExpected statement, got expression\n\033[90m{script}, line {tokens[where+x][2]}\033[0m")
                sys.exit(1)

            where = nw
            if mainparser:
                result.append(node)
                continue
            else:
                return node, where

        print(f"\033[1;31mFATAL:\033[0m Syntax Error\nUnknown token type '{tokentype}' value '{tokenvalue}' (parsing as statement)\n\033[90m{script}\033[0m")
        sys.exit(1)

    if len(result) == 0:
        print(f"\033[33mWARNING:\033[0m Parser returned nothing (empty list)\n\033[90m{script}\033[0m")
        return
    return result, where





tokens = lexer()
nodes = parser(tokens, 0, True)
if nodes is None: sys.exit(0)
else: nodes = nodes[0]

if verbose == True: print(f"\n\033[1mPARSER NODES:\033[0m\n\n{visualiseAST(nodes)}\n")


def execute (nodes, env, exitonerror=True):
    try:
        for node in nodes:
            if isinstance(node, assignment):
                for i, v in enumerate(node.left):
                    if not len(node.right) > i:
                        if type(v) == varieable:
                            env.setvar(v.name, None, (node.type == "local"))
                            continue
                        elif type(v) in (indexaccess, memberaccess):
                            if type(v) == indexaccess: evaluate(v.object, env).setchild(evaluate(v.index, env), None, (node.type == "local"))
                            else: evaluate(v.object, env).setchild(v.child, None, (node.type == "local"))
                            continue
                        else:
                            luauberror(f"Invalid left side for assignment (expected variable, memberaccess or indexaccess, got {type(v).__name__})")

                    if type(v) == varieable:
                        env.setvar(v.name, evaluate(node.right[i], env), (node.type == "local"))
                    elif type(v) in (indexaccess, memberaccess):
                        if type(v) == indexaccess: evaluate(v.object, env).setchild(evaluate(v.index, env), evaluate(node.right[i], env), (node.type == "local"))
                        else: evaluate(v.object, env).setchild(v.child, evaluate(node.right[i], env), (node.type == "local"))
                    else:
                        luauberror(f"Invalid left side for assignment (expected variable, memberaccess or indexaccess, got {type(v).__name__})")
                        sys.exit(1)

            if isinstance(node, ASTfunctioncall):
                funct = evaluate(node.function, env)
                args = [evaluate(arg, env) for arg in node.args]

                if isinstance(funct, function):
                    pass #temporary
                elif callable(funct):
                    funct(*args)
                else:
                    luauberror(f"{type(funct).__name__} is not callable")

            if isinstance(node, IFstatement):
                condition = evaluate(node.condition, env)

                if istruthy(condition):
                    ienv = ENV(env)
                    execute(node.body, ienv)
                else:
                    eenv = ENV(env)
                    execute(node.ifnot, eenv)
    except RUNTIMEEXCEPTION as e:
        print(*e.args)
        sys.exit(1)

globalenv = ENV()
gvars = {"root": DataModel(), "print": luaubprint, "warn": luaubwarn, "error": luauberror, "script": me, "wait": wait,
    "math": table({"e": math.e, "pi": math.pi, "huge": math.inf, "inf": math.inf, "floor": mfloor, "ceil": mceil, "abs": mabs, "sin": sin, "sinh": sinh, "cos": cos, "cosh": cosh, "tan": tan, "tanh": tanh, "asin": asin, "acos": acos, "atan": atan, "round": mround, "sqrt": sqrt, "random": rand, "pow": mpow, "rad": rad, "deg": deg, "fmod": fmod, "modf": modf, "nan": math.nan, "phi": (1+math.sqrt(5))/2, "tau": math.pi*2, "sqrt2": sqrt(2), "isnan": isnan, "isinf": isinf, "ishuge": isinf, "isfinite": isfinite, "min": mmin, "max": mmax, "clamp": clamp, "exp": mexp, "log": mlog, "log10": mlog10, "frexp": mfrexp, "ldexp": mldexp, "lerp": mlerp, "larp": mlerp, "noise": mnoise, "map": mmap, "randomseed": mrandseed}),
    "version": gver}
globalenv.setvar("root", gvars["root"])
globalenv.setvar("game", gvars["root"])
globalenv.setvar("print", gvars["print"])
globalenv.setvar("warn", gvars["warn"])
globalenv.setvar("error", gvars["error"])
globalenv.setvar("script", gvars["script"])
globalenv.setvar("wait", gvars["wait"])
globalenv.setvar("math", gvars["math"])
globalenv.setvar("version", gvars["version"])
globalenv.setvar("_VERSION", version)


execute(nodes, globalenv)
