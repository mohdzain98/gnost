package api

import (
	"github.com/gin-gonic/gin"

	"example.com/shop/internal/store"
)

const itemsPath = "/items"

// NewRouter wires the handlers. handlers.go uses itemsPath, so the two files of this package
// depend on each other; that is normal in Go and not a cycle.
func NewRouter(items store.Store) *gin.Engine {
	engine := gin.New()
	h := handler{items: items}
	engine.GET(itemsPath, h.list)
	return engine
}
