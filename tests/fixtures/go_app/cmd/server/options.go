package main

import "flag"

type options struct {
	addr string
}

func readOptions() options {
	addr := flag.String("addr", ":8080", "address to listen on")
	flag.Parse()
	return options{addr: *addr}
}
