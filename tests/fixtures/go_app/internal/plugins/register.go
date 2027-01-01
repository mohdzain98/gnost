// Package plugins registers itself when it is imported.
package plugins

import "log"

func init() {
	log.Println("plugins:", Names())
}
