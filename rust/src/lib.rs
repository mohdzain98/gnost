//! GNOST's Rust core. In 0.9.0 it holds only the style statistics of `gnost learn`, checked against
//! the Python version by a parity test; nothing in the product calls it yet.

mod style;
mod text;

use std::collections::HashMap;
use std::fs;

use pyo3::prelude::*;
use rayon::prelude::*;

/// The style counts of one file; `has_error` means Python's own numbers must be used for it.
#[pyclass(get_all)]
#[derive(Clone)]
pub struct StyleResult {
    path: String,
    has_error: bool,
    loc: usize,
    groups: HashMap<String, HashMap<String, u64>>,
}

fn read_file(path: &str) -> StyleResult {
    let failed = |loc| StyleResult {
        path: path.to_string(),
        has_error: true,
        loc,
        groups: HashMap::new(),
    };
    let Ok(bytes) = fs::read(path) else {
        return failed(0);
    };
    let content = text::decode(&bytes);
    let loc = text::count_lines(&content);
    match style::read_style(&content) {
        Some(groups) => StyleResult {
            path: path.to_string(),
            has_error: false,
            loc,
            groups,
        },
        None => failed(loc),
    }
}

/// The style counts of each path, in order, read in parallel with the GIL released.
#[pyfunction]
fn style_stats(py: Python<'_>, paths: Vec<String>) -> Vec<StyleResult> {
    py.detach(|| paths.par_iter().map(|path| read_file(path)).collect())
}

#[pymodule]
fn gnost_core(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_class::<StyleResult>()?;
    module.add_function(wrap_pyfunction!(style_stats, module)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_file_that_does_not_parse_asks_for_the_python_fallback() {
        let dir = std::env::temp_dir().join("gnost_core_test_bad.py");
        fs::write(&dir, "def (:\n").unwrap();
        let result = read_file(dir.to_str().unwrap());
        assert!(result.has_error);
        assert!(result.groups.is_empty());
    }

    #[test]
    fn a_missing_file_asks_for_the_python_fallback() {
        assert!(read_file("/no/such/file.py").has_error);
    }
}
