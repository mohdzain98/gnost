"""The Rust core's facts (`gnost._core`) must equal what the Python extractor reads from the same file.

Compared field by field on edge-case snippets, on files that do not parse, and on GNOST itself.
Skipped when the core is not built (`make core`).
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

from gnost.facts import PythonFactsExtractor
from gnost.facts.native import NativeFacts, read_native

core = pytest.importorskip("gnost._core")

MATCH_SNIPPETS = (
    "match",
    "measures_match",
    "symbols_match_imports",
    "calls_in_fstring_spec",  # 3.9 places calls in an f-string format spec wrongly
)  # Python 3.9 cannot read these like the core does
SNIPPETS = {
    "plain": "import os\nimport a.b as c\nimport x, y\n",
    "from": "from a import b, c as d\nfrom . import e\nfrom ..pkg.mod import f\nfrom m import *\n",
    "nested": "import top\ndef f():\n    import inner\n    class K:\n        import in_class\nclass C:\n    import member\n    def m(self):\n        from x import y\nasync def g():\n    import in_async\n",
    "type_checking": "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    import only_types\nelse:\n    import runtime\nimport typing\nif typing.TYPE_CHECKING:\n    from t import U\nelif X:\n    import elif_branch\nelse:\n    import last\n",
    "elif_type_checking": "if X:\n    import a\nelif TYPE_CHECKING:\n    import b\nelif Y:\n    import c\nelse:\n    import d\n",
    "try_import": "try:\n    import fast\nexcept ImportError:\n    import slow\nfinally:\n    import done\nwith ctx():\n    import inside\nfor i in x:\n    import loop\n",
    "same_target": "import b\nimport a\nfrom b import z\nimport a\nfrom a import y\n",
    "guard": "def main(): ...\nif __name__ == '__main__':\n    main()\n",
    "guard_reversed": "if '__main__' == __name__:\n    pass\n",
    "guard_elif": 'if x:\n    pass\nelif __name__ == "__main__":\n    pass\n',
    "guard_in_function": "def f():\n    if __name__ == '__main__':\n        pass\n",
    "not_a_guard": "if __name__ != '__main__':\n    pass\nif __name__ == 'other':\n    pass\nif a == b == c:\n    pass\n",
    "calls": "import fastapi\nfrom flask import Flask\napp = Flask(__name__)\napi = fastapi.FastAPI()\n@app.route('/')\ndef index(): ...\nf()()\nx[0]()\nuvicorn.run(app)\nother.run(app)\nfoo.uvicorn.run()\n",
    "calls_in_expressions": "def f(a=g(), *, b: h() = 1) -> i():\n    return [j() for _ in k()] + {l(): m() for _ in n()}.get(o())\nx = lambda: p()\ny = f'{q()}{r(1)}'\n",
    "calls_in_fstring_spec": "def f():\n    return f'{q()}{r(1)!s:{s()}}'\n",
    "modules": "import os.path, xml.etree\nfrom concurrent.futures import x\nfrom . import y\nfrom .a import z\n",
    "generated_marker": "# This file is auto-generated. Do not touch.\nx = 1\n",
    "late_marker": "a\nb\nc\nd\ne\n# do not edit\n",
    "complexity": "if a and b or c:\n    pass\nx = a ?? b\ny = c?.d\nz = a ? b : c\nwhile x: pass\nfor i in x: pass\nraise\nelif_ = 1\n",
    "crlf": "import a\r\nif __name__ == '__main__':\r\n    pass\r\n",
    "unicode": "import émoji\nname = 'ünïcode'\nif x:\n    pass\n",
    "match": "import m\ndef f(x):\n    match x:\n        case 1:\n            import c\n",
    "empty": "",
    "measures": "def f(a, b):\n    if a and b or c:\n        pass\n    elif d:\n        pass\n    else:\n        pass\n    for x in a:\n        pass\n    else:\n        pass\n    while a: pass\n    assert a\n    y = 1 if a else 2\n    z = [i for i in a if i if j for k in l]\n    lam = lambda q: q and r\n    try:\n        pass\n    except A:\n        pass\n    except B:\n        raise\n    else:\n        pass\n    finally:\n        pass\n    def closure():\n        if a: pass\n    return {k: v for k, v in a}\n",
    "measures_classes": "class A:\n    x = 1 if a else 2\n    def m(self):\n        if a: pass\n    def n(self):\n        for i in a:\n            if i: pass\n    class Inner:\n        def deep(self):\n            if a: pass\n            if b: pass\nclass B:\n    pass\nclass C:\n    def only(self):\n        while a: pass\n    if x:\n        def cond(self): pass\n",
    "measures_module": "if a:\n    def f():\n        if b: pass\ntry:\n    def g(): pass\nexcept E:\n    pass\nwith c():\n    def h():\n        with d(): pass\n",
    "measures_handlers": "try:\n    a()\nexcept A:\n    pass\nexcept B:\n    log.error('x')\nexcept C:\n    warn('x')\nexcept D:\n    print('x')\nexcept E:\n    try:\n        b()\n    except F:\n        pass\nexcept make.error():\n    pass\ndef f():\n    try: pass\n    except Exception: x = 1\n",
    "measures_match": "def f(x):\n    match x:\n        case 1:\n            pass\n        case [a, b] if a and b:\n            pass\n        case _:\n            pass\n    match x:\n        case 1: pass\n        case other: pass\n    match x:\n        case 1: pass\n        case 2 | 3: pass\n",
    "symbols": "import a.b as ab, c.d\nfrom m import n as k, *\nclass A(B, mod.C, D):\n    x = helper()\n    def m(self):\n        self.go(); cls.make(); obj.run(); plain()\n    async def n(self): other.thing()\n    class Inner:\n        def hidden(self): nope()\n@deco(1)\ndef f(a=g(), *, b=h()):\n    return [i() for i in j()]\n@deco2\nasync def f2(): k.call(x)(y)\nf()\nvalue = compute(1)\nif __name__ == '__main__':\n    main()\n    other.run()\n",
    "symbols_redefined": "def f(): a()\ndef g(): b()\ndef f(): c()\nclass K: pass\nclass K(Base): pass\nf()\nclass K:\n    def f(self): d()\n",
    "symbols_same_line": "def f():\n    x = a(b()) + c(d(e()), g())\n    h(i)(j(k()))\n",
    "symbols_deep_imports": "import top\ndef f():\n    import top as inner\n    from m import top\ntry:\n    import t\nexcept E:\n    import t as t2\nelse:\n    from q import t\nif A:\n    import w\nelif B:\n    from w2 import w\nelse:\n    import w as w3\n",
    "symbols_match_imports": "import t\nmatch x:\n    case 1:\n        import t\n        from q import u\n",
    "symbols_guard_variants": "if x:\n    pass\nelif __name__ == '__main__':\n    a()\nif __name__ == '__main__':\n    pass\nelse:\n    b()\n",
    "symbols_no_calls": "import os\nx = 1\ndef f(): pass\n",
    "symbols_lines": "\n\n@d\n@e()\nclass K:\n    @property\n    def p(self):\n        z()\n\n\nasync def a():\n    pass\n",
    "routes": "import fastapi\nfrom flask import Flask, Blueprint\napp = FastAPI(title='x')\napi = APIRouter(prefix='/v1', tags=['t'])\nbp = Blueprint('bp', __name__, url_prefix='/bp')\nrest = DefaultRouter()\nr2 = Router(prefix='')\napp.include_router(api, prefix='/api')\napp.include_router(chat.router)\napp.register_blueprint(bp, url_prefix=dyn)\nrest.register('users', UserViewSet)\nrest.register('x', views.XSet)\nrest.register(dyn, Y)\n@app.get('/a')\nasync def a(): ...\n@api.post(path='/b')\ndef b(): ...\n@bp.route('/c', methods=['get', 'post'])\ndef c(): ...\n@bp.route(rule='/d')\ndef d(): ...\n@app.api_route('/e', methods=('put',))\ndef e(): ...\n@app.websocket('/ws')\nasync def ws(): ...\n@app.get(dyn)\ndef f(): ...\n@app.get(f'/{x}')\ndef g(): ...\n@app.middleware('http')\ndef h(): ...\n@plain\ndef i(): ...\n@a.b.get('/n')\ndef j(): ...\n",
    "routes_nested": "def build():\n    app = Flask(__name__)\n    app.register_blueprint(bp)\n    @app.route('/in')\n    def inner(): ...\nclass K:\n    r = APIRouter(prefix='/k')\n    @r.get('/m')\n    def m(self): ...\napp = FastAPI()\nx = [app.include_router(a), app.include_router(b)]\nrouter = APIRouter(prefix='/late')\n",
    "routes_urls": "urlpatterns = [\n    path('a/', views.a),\n    path('b/', V.as_view()),\n    re_path(r'^c$', c),\n    url('d', include('pkg.urls')),\n    path('e/', include(router.urls)),\n    path('f/', include(other.mod)),\n    path(dyn, include()),\n    path('g/', lambda r: 1),\n    path('h/'),\n    foo('i', j),\n    path('k/', a.b.c),\n]\nurlpatterns += [path('z/', z)]\nurlpatterns += path('q/', q),\nurlpatterns = (path('t/', t),)\nurlpatterns = {path('s/', s)}\nother = [path('o/', o)]\n",
    "blank": "\n\n  \n",
}
BROKEN = {
    "python2": "import os\nprint 'hello'\nfrom . import sib\nfrom ..up import thing\n",
    "syntax": "import a\ndef (:\nif __name__ == '__main__':\n",
    "entry_text": "Flask (app)\nFastAPI(\nuvicorn.run(x)\n  from x import y\n",
    "null": "import a\x00\nprint 'x'\n",
}


def write(directory: Path, name: str, content: bytes, folder: str = "") -> Path:
    path = directory / folder / f"{name}.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def _symbols(symbols: Any) -> Any:
    """The call-graph symbols as plain values, with the order of every dict."""
    if symbols is None:
        return None
    return {
        "functions": [
            (
                q,
                f.file,
                f.qualname,
                f.line,
                [(c.kind, c.base, c.name, c.line) for c in f.calls],
            )
            for q, f in symbols.functions.items()
        ],
        "classes": list(symbols.classes.items()),
        "imports": list(symbols.imports.items()),
    }


def describe(facts: Any) -> dict[str, Any]:
    """The facts the core reads, as plain values (ImportEdge has no equality)."""
    signals = facts.signals
    return {
        "has_error": facts.has_error,
        "loc": facts.loc,
        "generated": getattr(facts, "generated", None),
        "complexity": facts.estimated_complexity,
        "imports": [
            (e.target, tuple(e.names), e.level, e.deferred) for e in facts.imports
        ],
        "entry_reasons": tuple(facts.entry_reasons),
        "imported": sorted(signals.imported) if signals else None,
        "called": sorted(signals.called) if signals else None,
        "symbols": _symbols(facts.symbols),
        "routes": facts.routes,
        "measures": (facts.measures.complexity, facts.measures.silent_handlers)
        if facts.measures
        else None,
    }


def python_facts(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    return describe(PythonFactsExtractor().extract(str(path), text))


def rust_facts(path: Path) -> dict[str, Any]:
    native: NativeFacts = read_native(core, [str(path)], False)[str(path)]
    return describe(native)


@pytest.mark.parametrize("name", sorted(SNIPPETS))
def test_a_snippet_gives_the_same_facts(tmp_path: Path, name: str) -> None:
    if name in MATCH_SNIPPETS and sys.version_info < (3, 10):
        pytest.skip("Python 3.9 reads this differently (match, f-string format spec)")
    path = write(tmp_path, name, SNIPPETS[name].encode())
    assert rust_facts(path) == python_facts(path)


@pytest.mark.parametrize("name", sorted(BROKEN))
def test_a_file_that_does_not_parse_gives_the_same_text_facts(
    tmp_path: Path, name: str
) -> None:
    path = write(tmp_path, name, BROKEN[name].encode())
    rust = rust_facts(path)
    assert rust["has_error"] and rust == python_facts(path)


def test_bad_bytes_are_dropped_like_python(tmp_path: Path) -> None:
    path = write(tmp_path, "bytes", b"import a\n\xff\xfe\nimport b  # \xc3\n")
    assert rust_facts(path) == python_facts(path)


@pytest.mark.parametrize("folder", ["generated", "gen", "pkg/__generated__"])
def test_generated_folders_are_found(tmp_path: Path, folder: str) -> None:
    path = write(tmp_path, "mod", b"x = 1\n", folder)
    assert rust_facts(path)["generated"] is True
    assert rust_facts(path) == python_facts(path)


def test_the_store_gives_the_same_facts_with_and_without_the_core(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from gnost.facts import FactsStore

    monkeypatch.delenv("GNOST_CORE", raising=False)
    path = write(tmp_path, "m", SNIPPETS["calls"].encode())
    with_core = FactsStore()
    assert with_core.prefetch([str(path)])
    monkeypatch.setenv("GNOST_CORE", "python")
    without = FactsStore()
    got, expected = with_core.get(str(path)), without.get(str(path))
    assert got is not None and expected is not None
    assert describe(got) == describe(expected)
    assert got.symbols == expected.symbols and got.routes == expected.routes


def test_gnost_itself_gives_the_same_facts() -> None:
    root = Path(__file__).resolve().parents[2]
    paths = sorted((root / "gnost").rglob("*.py")) + sorted(
        (root / "scripts").rglob("*.py")
    )
    found = read_native(core, [str(p) for p in paths], False)
    for path in paths:
        text = path.read_text(encoding="utf-8", errors="ignore")
        expected = describe(PythonFactsExtractor().extract(str(path), text))
        assert describe(found[str(path)]) == expected, path
