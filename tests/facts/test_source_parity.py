"""The Rust core must read JavaScript, TypeScript and Java files like the Python adapters do.

Each snippet goes through an adapter with and without the core's prefetch; imports and entry
reasons must be equal. Skipped when the core is not built (`make core`).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from gnost.languages.java import JavaAdapter
from gnost.languages.javascript import JavaScriptAdapter
from gnost.languages.typescript import TypeScriptAdapter

pytest.importorskip("gnost._core")

ECMASCRIPT = {
    "app.js": "import a from 'a';\nimport {b, c} from \"b\";\nimport * as d from './d';\nimport 'side';\nexport * from 'reexp';\nexport {x} from 'named';\nconst r = require('req');\nconst l = import('lazy');\nrequire(dyn);\nrequire(`tpl`);\nrequire(`t${x}`);\nimport('a\\n');\n",
    "types.ts": "import type {T} from 't1';\nimport {type A, type B} from 't2';\nimport {type C, D} from 't3';\nimport type X, {Y} from 't4';\nexport type {Z} from 't5';\nexport {type W} from 't6';\nimport eq = require('eqreq');\nimport {} from 'empty';\nimport e from '';\n",
    "view.tsx": "import React from 'react';\nconst V = () => <div>{require('inner')}</div>;\nexport default V;\n",
    "comments.js": "// import fake from 'fake'\n/* require('fake2') */\nconst s = \"import x from 'str'\";\nimport real from 'real';\n",
    "dupes.js": "import a from 'dup';\nimport('dup');\nimport('only-lazy');\nimport type {T} from 'x';\nimport y from 'x';\n",
    "server.js": "const app = express();\napp.listen(3000);\n",
    "server2.js": "http.createServer(h)\nhttps.listen (443)\n",
    "nolisten.js": "foo.listen(1);\nmylisten(2)\n",
    "index.js": "module.exports = 1;\n",
    "broken.js": "import a from 'ok';\nfunction ( {\nrequire('after');\n",
    "unicode.js": "import é from 'ünï';\nconst s = 'ü';\n",
    "crlf.js": "import a from 'a';\r\nimport b from 'b';\r\n",
    "empty.js": "",
    "module.mjs": "import a from 'm';\n",
    "c.cjs": "const a = require('c');\n",
    "x.jsx": "import R from 'r';\nconst a = <A b={require('j')}/>;\n",
}
JAVA = {
    "Main.java": "package com.acme;\n\nimport java.util.List;\nimport static org.junit.Assert.assertEquals;\nimport static org.x.Util.*;\nimport org.y.*;\nimport org.z.Z;\n\n@SpringBootApplication\npublic class Main implements CommandLineRunner {\n    public static void main(String[] args) {\n        Helper.run();\n        Config.VALUE.go();\n        List<Model> m = new ArrayList<>();\n        other.Thing t;\n        lower.run();\n    }\n    @Service class Inner {}\n}\n",
    "NoPackage.java": "import a.B;\nclass C { D d; }\n",
    "Types.java": "package p.q;\ninterface I {}\nenum E { A }\nrecord R(int x) {}\n@interface An {}\nclass K extends Base implements I { E e; R r; An a; Unknown u; }\n",
    "Static.java": "package s;\nimport static a.b.C.member;\nimport static a.b.D.*;\nimport static simple;\nclass S { }\n",
    "Dupes.java": "package d;\nimport x.Y;\nimport x.Y;\nclass D { Y y; Z z; Z zz; }\n",
    "Runner.java": "class A implements CommandLineRunner {}\n",
    "Broken.java": "package b;\nclass { void (\nimport a.B;\nclass Q { Missing m; }\n",
    "Unicode.java": "package u;\nclass Ü { Éa x; ünder y; }\n",
}


def read(adapter: object, path: Path, with_core: bool) -> tuple[object, object]:
    """Imports and entry reasons of one file, as the adapter reports them."""
    content = path.read_text(encoding="utf-8", errors="ignore")
    if with_core:
        adapter.native.prefetch([str(path)])  # type: ignore[attr-defined]
    imports = adapter.detect_imports(str(path), content)  # type: ignore[attr-defined]
    entries = adapter.detect_entry_points([str(path)])  # type: ignore[attr-defined]
    return (
        [(e.target, e.deferred) for e in imports],
        [e.reason for e in entries],
    )


@pytest.mark.parametrize("name", sorted(ECMASCRIPT))
def test_a_javascript_or_typescript_file_gives_the_same_facts(
    tmp_path: Path, name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("GNOST_CORE", raising=False)
    path = tmp_path / name
    path.write_bytes(ECMASCRIPT[name].encode())
    adapter_type = (
        TypeScriptAdapter if path.suffix in (".ts", ".tsx") else JavaScriptAdapter
    )
    assert read(adapter_type(), path, True) == read(adapter_type(), path, False)


@pytest.mark.parametrize("name", sorted(JAVA))
def test_a_java_file_gives_the_same_facts(
    tmp_path: Path, name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("GNOST_CORE", raising=False)
    path = tmp_path / name
    path.write_bytes(JAVA[name].encode())
    assert read(JavaAdapter(), path, True) == read(JavaAdapter(), path, False)


def test_the_core_really_read_the_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("GNOST_CORE", raising=False)
    path = tmp_path / "a.js"
    path.write_text("import a from 'a';\n")
    adapter = JavaScriptAdapter()
    adapter.native.prefetch([str(path)])
    found = adapter.native.get(str(path))
    assert found is not None and found.imports == (("a", False),)


def test_a_missing_file_is_left_to_python(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("GNOST_CORE", raising=False)
    adapter = JavaScriptAdapter()
    adapter.native.prefetch([str(tmp_path / "gone.js")])
    assert adapter.native.get(str(tmp_path / "gone.js")) is None
