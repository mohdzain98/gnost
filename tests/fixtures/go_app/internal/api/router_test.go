package api

import (
	"testing"

	"example.com/shop/internal/store"
)

func TestNewRouter(t *testing.T) {
	if NewRouter(store.NewMemory()) == nil {
		t.Fatal("no router")
	}
}
