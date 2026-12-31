package service

import "fmt"

func work(name string) {
	// expect: OBS-PRINT-LOGGING
	fmt.Println("start")
	fmt.Printf("%s", name)
	fmt.Print(name)
	println(name)
	print(name)
}
