//! Reading a file as GNOST's Python code does: UTF-8 with bad bytes dropped, newlines folded to `\n`.

/// The text of a file: invalid UTF-8 is dropped (not replaced) and `\r\n` and `\r` become `\n`.
pub fn decode(bytes: &[u8]) -> String {
    let mut text = String::with_capacity(bytes.len());
    for chunk in bytes.utf8_chunks() {
        text.push_str(chunk.valid());
    }
    if text.contains('\r') {
        text = text.replace("\r\n", "\n").replace('\r', "\n");
    }
    text
}

/// What Python's `str.splitlines` treats as the end of a line.
fn is_line_break(c: char) -> bool {
    matches!(
        c,
        '\n' | '\r'
            | '\x0b'
            | '\x0c'
            | '\x1c'
            | '\x1d'
            | '\x1e'
            | '\u{85}'
            | '\u{2028}'
            | '\u{2029}'
    )
}

/// What Python's `str.strip` removes.
fn is_blank_char(c: char) -> bool {
    c.is_whitespace() || ('\x1c'..='\x1f').contains(&c)
}

/// Non-blank lines of code, like `gnost.facts.text.count_lines`.
pub fn count_lines(text: &str) -> usize {
    text.split(is_line_break)
        .filter(|line| !line.chars().all(is_blank_char))
        .count()
}

/// Byte offsets where each line starts (lines end at `\n`, the only break left after `decode`).
pub fn line_starts(text: &str) -> Vec<usize> {
    let mut starts = vec![0];
    starts.extend(text.match_indices('\n').map(|(at, _)| at + 1));
    starts
}

/// The 1-based line of a byte offset.
pub fn line_of(starts: &[usize], offset: usize) -> usize {
    starts.partition_point(|&start| start <= offset)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn bad_bytes_are_dropped_and_newlines_folded() {
        assert_eq!(decode(b"a\xffb\r\nc\rd"), "ab\nc\nd");
    }

    #[test]
    fn blank_lines_are_not_counted() {
        assert_eq!(count_lines("a\n\n  \nb\n"), 2);
        assert_eq!(count_lines(""), 0);
    }

    #[test]
    fn unusual_line_breaks_split_like_python() {
        assert_eq!(count_lines("a\u{2028}b\x0cc"), 3);
    }

    #[test]
    fn offsets_map_to_lines() {
        let starts = line_starts("ab\ncd\n");
        assert_eq!(line_of(&starts, 0), 1);
        assert_eq!(line_of(&starts, 3), 2);
        assert_eq!(line_of(&starts, 5), 2);
    }
}
