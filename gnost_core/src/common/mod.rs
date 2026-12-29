//! What every language reader shares: the Python-compatible file reading, the tree-sitter wrapper and the
//! style-count type that `gnost learn` merges across files.

use std::collections::HashMap;

pub mod syntax;
pub mod text;

/// Counts per option of each style group, merged across files by adding.
pub type Groups = HashMap<String, HashMap<String, u64>>;
