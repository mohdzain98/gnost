// Package gin stands in for the vendored library; GNOST must not read it.
package gin

type Engine struct{}

func New() *Engine { return &Engine{} }
