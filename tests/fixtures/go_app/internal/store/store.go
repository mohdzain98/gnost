// Package store keeps the items of the shop.
package store

// Item is one thing for sale.
type Item struct {
	Name string
}

// Store gives the items.
type Store interface {
	All() []Item
}
