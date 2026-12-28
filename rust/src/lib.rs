//! GNOST's Rust core, the module `gnost._core`. `extract` reads many files in parallel and returns
//! plain tuples that `gnost/facts/native.py` turns into facts. The Python readers stay as the oracle.

mod style;
mod text;

use std::fs;

use pyo3::prelude::*;
use rayon::prelude::*;

use style::Groups;

/// Bumped when the shape of `extract`'s result changes; Python refuses a core with another number.
const CONTRACT: u32 = 1;

/// One file's facts as plain values: (path, has_error, loc, style groups or None).
/// `has_error` means Python's own reader must be used for that file.
type Row = (String, bool, usize, Option<Groups>);

fn read_file(path: &str, want_style: bool) -> Row {
    let failed = |loc| (path.to_string(), true, loc, None);
    let Ok(bytes) = fs::read(path) else {
        return failed(0);
    };
    let content = text::decode(&bytes);
    let loc = text::count_lines(&content);
    if !want_style {
        return (path.to_string(), false, loc, None);
    }
    match style::read_style(&content) {
        Some(groups) => (path.to_string(), false, loc, Some(groups)),
        None => failed(loc),
    }
}

/// The facts of each path, in order, read in parallel with the GIL released.
#[pyfunction]
fn extract(py: Python<'_>, paths: Vec<String>, want_style: bool) -> Vec<Row> {
    py.detach(|| {
        paths
            .par_iter()
            .map(|path| read_file(path, want_style))
            .collect()
    })
}

#[pymodule]
fn _core(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add("CONTRACT", CONTRACT)?;
    module.add_function(wrap_pyfunction!(extract, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_file_that_does_not_parse_asks_for_the_python_fallback() {
        let dir = std::env::temp_dir().join("gnost_core_test_bad.py");
        fs::write(&dir, "def (:\n").unwrap();
        let (_, has_error, _, groups) = read_file(dir.to_str().unwrap(), true);
        assert!(has_error);
        assert!(groups.is_none());
    }

    #[test]
    fn style_is_left_out_unless_asked_for() {
        let path = std::env::temp_dir().join("gnost_core_test_ok.py");
        fs::write(&path, "x = 1\n").unwrap();
        let (_, has_error, loc, groups) = read_file(path.to_str().unwrap(), false);
        assert!(!has_error && loc == 1 && groups.is_none());
    }

    #[test]
    fn a_missing_file_asks_for_the_python_fallback() {
        assert!(read_file("/no/such/file.py", true).1);
    }
}
