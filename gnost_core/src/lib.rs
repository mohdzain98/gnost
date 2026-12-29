//! GNOST's Rust core, the module `gnost._core`. `extract` reads many files in parallel and returns
//! plain tuples that `gnost/facts/native.py` turns into facts. The Python readers stay as the oracle.

mod common;
mod ecmascript;
mod java;
mod python;
mod rules;
mod source;
mod ui;

use pyo3::prelude::*;
use rayon::prelude::*;

use python::RawFacts;
use source::RawSource;

/// Bumped when the shape of `RawFacts` changes; Python refuses a core with another number.
const CONTRACT: u32 = 9;

/// The facts of each path, in order, read in parallel with the GIL released.
#[pyfunction]
fn extract(py: Python<'_>, paths: Vec<String>, want_style: bool) -> Vec<RawFacts> {
    py.detach(|| {
        paths
            .par_iter()
            .map(|path| python::read_python(path, want_style))
            .collect()
    })
}

/// The imports and entry reasons of JavaScript, TypeScript and Java files, in order of the paths.
#[pyfunction]
fn extract_source(py: Python<'_>, paths: Vec<String>, want_style: bool) -> Vec<RawSource> {
    py.detach(|| {
        paths
            .par_iter()
            .map_init(tree_sitter::Parser::new, |parser, path| {
                source::read_source(path, parser, want_style)
            })
            .collect()
    })
}

/// The hits of the JavaScript, TypeScript and Java rules; each job is a path and the rule ids to run on it.
#[pyfunction]
fn check_rules(
    py: Python<'_>,
    jobs: Vec<(String, Vec<String>)>,
    limits: std::collections::HashMap<String, usize>,
) -> PyResult<Vec<rules::RawRules>> {
    rules::check(py, jobs, &limits)
}

/// The UI counts (Tailwind classes, CSS, component libraries) of each path, in order, in parallel.
#[pyfunction]
fn extract_ui(py: Python<'_>, paths: Vec<String>) -> Vec<ui::RawUi> {
    py.detach(|| {
        paths
            .par_iter()
            .map_init(tree_sitter::Parser::new, |parser, path| {
                ui::read_ui(path, parser)
            })
            .collect()
    })
}

#[pymodule]
fn _core(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add("CONTRACT", CONTRACT)?;
    module.add_class::<RawFacts>()?;
    module.add_class::<python::RawSymbols>()?;
    module.add_class::<python::RawRoutes>()?;
    module.add_class::<RawSource>()?;
    module.add_class::<ui::RawUi>()?;
    module.add_class::<rules::RawRules>()?;
    module.add_function(wrap_pyfunction!(extract, module)?)?;
    module.add_function(wrap_pyfunction!(extract_source, module)?)?;
    module.add_function(wrap_pyfunction!(check_rules, module)?)?;
    module.add_function(wrap_pyfunction!(extract_ui, module)?)?;
    Ok(())
}
