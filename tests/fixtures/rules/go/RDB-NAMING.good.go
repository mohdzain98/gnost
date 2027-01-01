package sample

const maxRetries = 3

var _ Reader = (*file)(nil)

var _hidden, trailing_ = 1, 2

type HTTPServer struct {
	user_id int
}

func (s *HTTPServer) loadUsers(raw_id int) {
	_, ok := s.find(raw_id)
	x2 := ok
	use(x2, s.user_id)
}
