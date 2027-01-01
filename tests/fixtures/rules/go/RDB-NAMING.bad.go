package sample

// expect: RDB-NAMING
func load_users() {}

type user_name string

const max_size = 3

var MAX_RETRIES = 3

func (s *sample) get_user() {
	first_name := "a"
	var last_name string
	const local_limit = 1
	use(first_name, last_name, local_limit)
}
