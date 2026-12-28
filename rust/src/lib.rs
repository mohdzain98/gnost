//! GNOST's Rust core, the module `gnost._core`. `extract` reads many files in parallel and returns
//! plain tuples that `gnost/facts/native.py` turns into facts. The Python readers stay as the oracle.

mod imports;
mod measures;
mod python;
mod routes;
mod style;
mod symbols;
mod text;
mod tree;

use pyo3::prelude::*;
use rayon::prelude::*;

use python::RawFacts;

/// Bumped when the shape of `RawFacts` changes; Python refuses a core with another number.
const CONTRACT: u32 = 5;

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

#[pymodule]
fn _core(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add("CONTRACT", CONTRACT)?;
    module.add_class::<RawFacts>()?;
    module.add_class::<symbols::RawSymbols>()?;
    module.add_class::<routes::RawRoutes>()?;
    module.add_function(wrap_pyfunction!(extract, module)?)?;
    Ok(())
}
