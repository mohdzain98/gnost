//! Helpers for the integration tests: write a file under the cargo test folder and read it back.

use std::fs;
use std::path::PathBuf;

/// Write `bytes` to a file called `name` in a folder of its own and return its path.
pub fn write(folder: &str, name: &str, bytes: &[u8]) -> String {
    let dir = PathBuf::from(env!("CARGO_TARGET_TMPDIR")).join(folder);
    fs::create_dir_all(&dir).expect("the test folder can be made");
    let path = dir.join(name);
    fs::write(&path, bytes).expect("the test file can be written");
    path.to_string_lossy().into_owned()
}
