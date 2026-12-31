package main

import (
	"fmt"

	"github.com/spf13/cobra"

	"example.com/shop/internal/store"
)

func main() {
	cmd := &cobra.Command{
		Use: "seed",
		Run: func(cmd *cobra.Command, args []string) {
			fmt.Println(len(store.NewMemory().All()))
		},
	}
	_ = cmd.Execute()
}
