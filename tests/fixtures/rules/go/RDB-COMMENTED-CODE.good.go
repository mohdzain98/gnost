//go:build linux

// Package sample stores things.
//
//	s, err := store.Open("a")
//	if err != nil {
//		return err
//	}
//	defer s.Close()
package sample

// Open opens a store.
//
//	s, err := store.Open("a")
//	if err != nil {
//		return err
//	}
//	defer s.Close()
func Open() {
	// return the value of the last step
	// if the file is missing, go to the next one
	step()

	// for a new store the first step is enough
	// switch to the slow path when it is not
	step()

	//nolint:errcheck
	//nolint:gosec
	step()
}

// Store is a store.
//
//	s, err := store.Open("a")
//	if err != nil {
//		return err
//	}
//	defer s.Close()
type Store struct {
	// Name is used like this:
	//	s, err := store.Open("a")
	//	if err != nil {
	//		return err
	//	}
	//	defer s.Close()
	Name string
}

// Opener opens.
type Opener interface {
	// Open is used like this:
	//	s, err := store.Open("a")
	//	if err != nil {
	//		return err
	//	}
	//	defer s.Close()
	Open() error
}

// Limit is used like this:
//
//	s, err := store.Open("a")
//	if err != nil {
//		return err
//	}
//	defer s.Close()
const Limit = 3
