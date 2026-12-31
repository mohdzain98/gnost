package store

import "fmt"

func Open(path string) *Store {
	if path == "" {
		// expect: ROB-PANIC
		panic("empty path")
	}
	return &Store{path}
}

func (s *Store) Get(key string) string {
	value, ok := s.items[key]
	if !ok {
		// expect: ROB-PANIC
		panic(fmt.Sprintf("no key %s", key))
	}
	return value
}

func Each(items []string) {
	walk(items, func(item string) {
		// expect: ROB-PANIC
		panic(item)
	})
}
