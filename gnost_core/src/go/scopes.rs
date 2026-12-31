//! Where names are bound inside one top-level Go declaration: at which bytes a name means a local, and
//! not an import or a name of the package.

use std::collections::BTreeMap;

/// The bindings of one top-level declaration.
#[derive(Default)]
pub struct Scopes<'s> {
    // For each local name, the byte ranges in which it is visible: sorted and disjoint once sealed.
    ranges: BTreeMap<&'s str, Vec<(usize, usize)>>,
}

impl<'s> Scopes<'s> {
    /// Record a name visible from byte `from` up to `to`.
    pub fn bind(&mut self, name: &'s str, from: usize, to: usize) {
        self.ranges.entry(name).or_default().push((from, to));
    }

    /// Sort and merge the ranges, so that `covers` can search them. Call once, after the last `bind`.
    pub fn seal(&mut self) {
        for ranges in self.ranges.values_mut() {
            ranges.sort_unstable();
            ranges.dedup_by(|next, kept| {
                let touches = next.0 <= kept.1;
                if touches {
                    kept.1 = kept.1.max(next.1);
                }
                touches
            });
        }
    }

    /// True when the name means a local at this byte.
    pub fn covers(&self, name: &str, at: usize) -> bool {
        self.ranges.get(name).is_some_and(|ranges| {
            let after = ranges.partition_point(|&(from, _)| from <= at);
            after
                .checked_sub(1)
                .and_then(|i| ranges.get(i))
                .is_some_and(|&(_, to)| at < to)
        })
    }
}

#[cfg(test)]
mod tests {
    use super::Scopes;

    #[test]
    fn a_name_is_covered_inside_its_ranges_only() {
        let mut scopes = Scopes::default();
        for (from, to) in [(20, 30), (5, 10), (6, 8), (9, 12)] {
            scopes.bind("a", from, to);
        }
        scopes.seal();
        let covered: Vec<usize> = (0..32).filter(|&at| scopes.covers("a", at)).collect();
        let expected: Vec<usize> = (5..12).chain(20..30).collect();
        assert_eq!(covered, expected);
        assert!(!scopes.covers("b", 6));
    }
}
