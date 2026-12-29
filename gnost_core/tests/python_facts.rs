//! Reading Python files through the public API of the core, from outside the crate.

mod common;

use _core::python::read_python;

const APP: &[u8] = b"import os\nfrom . import util\nimport json\n\ndef main():\n    return os.getcwd()\n\nif __name__ == '__main__':\n    main()\n";

#[test]
fn a_module_gives_its_imports_in_order_and_its_entry_reason() {
    let facts = read_python(&common::write("python", "app.py", APP), false);
    assert!(!facts.has_error);
    assert_eq!(facts.loc, 7);
    assert_eq!(facts.entry_reasons, vec!["__main__ guard"]);
    let targets: Vec<&str> = facts.imports.iter().map(|i| i.0.as_str()).collect();
    assert_eq!(targets, vec!["", "json", "os"]);
    assert_eq!(facts.imports[0].2, 1, "a relative import keeps its level");
}

#[test]
fn style_is_counted_only_when_asked() {
    let path = common::write("python", "style.py", APP);
    assert!(read_python(&path, false).style.is_none());
    let style = read_python(&path, true).style.expect("style was asked for");
    assert_eq!(style["imports.form"]["import"], 2);
    assert_eq!(style["imports.form"]["relative"], 1);
}

#[test]
fn a_file_that_does_not_parse_keeps_its_text_facts_and_is_flagged() {
    let path = common::write("python", "broken.py", b"import os\ndef broken(:\n");
    let facts = read_python(&path, false);
    assert!(facts.has_error);
    assert_eq!(facts.loc, 2);
    assert_eq!(facts.imports[0].0, "os", "the text-pattern import survives");
    assert!(facts.symbols.is_none());
}

#[test]
fn a_missing_file_comes_back_flagged_not_as_a_crash() {
    let facts = read_python("/no/such/folder/missing.py", true);
    assert!(facts.has_error);
    assert_eq!(facts.loc, 0);
    assert!(facts.imports.is_empty());
}

#[test]
fn the_same_file_read_on_many_threads_gives_the_same_facts() {
    let path = common::write("python", "threads.py", APP);
    let first = read_python(&path, true);
    let handles: Vec<_> = (0..8)
        .map(|_| {
            let path = path.clone();
            std::thread::spawn(move || read_python(&path, true))
        })
        .collect();
    for handle in handles {
        let again = handle.join().expect("a reader thread does not panic");
        assert_eq!(again.imports, first.imports);
        assert_eq!(again.style, first.style);
        assert_eq!(again.called, first.called);
    }
}
