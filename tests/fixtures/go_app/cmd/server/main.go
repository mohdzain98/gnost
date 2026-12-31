package main

import (
	"log"

	"example.com/shop/internal/api"
	_ "example.com/shop/internal/plugins"
	"example.com/shop/internal/store"
)

func main() {
	opts := readOptions()
	router := api.NewRouter(store.NewMemory())
	log.Fatal(router.Run(opts.addr))
}
