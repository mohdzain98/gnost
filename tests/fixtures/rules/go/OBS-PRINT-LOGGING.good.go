package service

import (
	"fmt"
	"log"
	"os"
)

func work(name string, p printer) string {
	log.Println("start")
	fmt.Fprintln(os.Stderr, name)
	p.Print(name)
	p.println(name)
	return fmt.Sprintf("%s", name)
}
