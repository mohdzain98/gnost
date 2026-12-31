package store

type memory struct {
	items []Item
}

// NewMemory returns a store that lives in memory.
func NewMemory() Store {
	return &memory{items: []Item{{Name: "tea"}}}
}

func (m *memory) All() []Item {
	return m.items
}
