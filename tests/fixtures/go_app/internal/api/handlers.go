package api

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"example.com/shop/internal/store"
)

type handler struct {
	items store.Store
}

func (h handler) list(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{"path": itemsPath, "items": h.items.All()})
}
