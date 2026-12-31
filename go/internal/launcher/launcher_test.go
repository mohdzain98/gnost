package launcher

import (
	"bytes"
	"errors"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"testing"
)

// asLauncher makes the test program behave as the launcher, so that a real process can be tested.
const asLauncher = "GNOST_TEST_AS_LAUNCHER"

func TestMain(m *testing.M) {
	if os.Getenv(asLauncher) != "" {
		os.Exit(Main(os.Args[1:]))
	}
	os.Exit(m.Run())
}

func TestTheVersionToRun(t *testing.T) {
	cases := []struct{ build, override, want string }{
		{"v0.12.0", "", "0.12.0"},
		{"v0.12.0", "0.11.0", "0.12.0"}, // an installed launcher stays pinned
		{"(devel)", "0.12.0", "0.12.0"},
		{"(devel)", "v0.12.0rc1", "0.12.0rc1"},
		{"v0.12.1-0.20261231101010-abcdefabcdef", "", ""},
		{"v0.12.0+dirty", "", ""},
		{"", "", ""},
	}
	for _, c := range cases {
		if got, err := wantedVersion(c.build, c.override); err != nil || got != c.want {
			t.Errorf("%q with GNOST_VERSION=%q: got %q, %v", c.build, c.override, got, err)
		}
	}
	for _, bad := range []string{"latest", "../../x", "1.2", "1.2.3/..", "1.2.3\n"} {
		if _, err := wantedVersion("(devel)", bad); err == nil {
			t.Errorf("GNOST_VERSION=%q was accepted", bad)
		}
	}
}

func TestAProgramOnThePathOfTheSameVersionIsUsed(t *testing.T) {
	other, _ := fakeGnost(t, "1.2.2")
	dir, exe := fakeGnost(t, "1.2.3")
	server := linuxRelease(t)
	l, _ := launcherFor(t, server)
	l.path = other + string(os.PathListSeparator) + dir
	got, err := l.find()
	must(t, err)
	if got != exe || server.requests() != nil {
		t.Fatalf("got %s, asked for %v", got, server.requests())
	}
}

func TestAProgramOnThePathOfAnotherVersionIsSkipped(t *testing.T) {
	dir, exe := fakeGnost(t, "1.2.2")
	l, log := launcherFor(t, linuxRelease(t))
	l.path = dir
	got, err := l.find()
	must(t, err)
	if got == exe || !strings.Contains(log.String(), "skipping "+exe) {
		t.Fatalf("got %s, log: %s", got, log)
	}
}

func TestALocalBuildUsesAnyVersionOnThePathAndElseExplains(t *testing.T) {
	l, _ := launcherFor(t, nil)
	l.version = ""
	if _, err := l.find(); err == nil || !strings.Contains(err.Error(), "GNOST_VERSION") {
		t.Fatalf("got %v", err)
	}
	dir, exe := fakeGnost(t, "0.9.0")
	l.path = dir
	got, err := l.find()
	must(t, err)
	if got != exe {
		t.Fatalf("got %s", got)
	}
}

func TestAFolderOnThePathThatIsRelativeIsNotSearched(t *testing.T) {
	dir, _ := fakeGnost(t, "1.2.3")
	before, err := os.Getwd()
	must(t, err)
	must(t, os.Chdir(dir))
	defer func() { must(t, os.Chdir(before)) }()
	l, _ := launcherFor(t, nil)
	l.path = "." + string(os.PathListSeparator)
	if got := l.onPath(); got != nil {
		t.Fatalf("found %v", got)
	}
}

// launch runs the launcher as its own process, installed as gnost in a folder of the PATH.
func launch(t *testing.T, env []string, path []string, args ...string) (stdout, stderr string, code int) {
	t.Helper()
	self, err := os.Executable()
	must(t, err)
	installed := filepath.Join(t.TempDir(), programName(runtime.GOOS))
	program, err := os.ReadFile(self)
	must(t, err)
	must(t, os.WriteFile(installed, program, 0o755))
	path = append([]string{filepath.Dir(installed)}, path...)
	cmd := exec.Command(installed, args...)
	cmd.Env = append(os.Environ(), asLauncher+"=1", "GNOST_VERSION=", "GNOST_HOME="+t.TempDir(),
		"PATH="+strings.Join(path, string(os.PathListSeparator)))
	cmd.Env = append(cmd.Env, env...)
	cmd.Stdin = strings.NewReader("input")
	var out, errs bytes.Buffer
	cmd.Stdout, cmd.Stderr = &out, &errs
	err = cmd.Run()
	var exit *exec.ExitError
	if err != nil && !errors.As(err, &exit) {
		t.Fatal(err)
	}
	return out.String(), errs.String(), cmd.ProcessState.ExitCode()
}

func TestArgumentsStreamsAndExitCodeGoThrough(t *testing.T) {
	dir, exe := fakeGnost(t, "1.2.3")
	script := `#!/bin/sh
if [ "$1" = version ]; then echo "gnost 1.2.3"; exit 0; fi
for a in "$@"; do echo "arg:$a"; done
echo "in:$(/bin/cat) probe:$GNOST_LAUNCHER_PROBE"
echo problem >&2
exit 7
`
	must(t, os.WriteFile(exe, []byte(script), 0o755))
	stdout, stderr, code := launch(t, nil, []string{dir}, "onboard", "a folder", "", "--depth=2")
	want := "arg:onboard\narg:a folder\narg:\narg:--depth=2\nin:input probe:\n"
	if stdout != want || stderr != "problem\n" || code != 7 {
		t.Fatalf("code %d\nstdout %q\nstderr %q", code, stdout, stderr)
	}
}

func TestTheLauncherDoesNotFindItselfOrAnotherLauncher(t *testing.T) {
	self, err := os.Executable()
	must(t, err)
	program, err := os.ReadFile(self)
	must(t, err)
	second := filepath.Join(t.TempDir(), programName(runtime.GOOS))
	must(t, os.WriteFile(second, program, 0o755))
	stdout, stderr, code := launch(t, []string{"GNOST_VERBOSE=1"}, []string{filepath.Dir(second)}, "version")
	if code != 1 || stdout != "" || !strings.Contains(stderr, "local build") {
		t.Fatalf("code %d\nstdout %q\nstderr %q", code, stdout, stderr)
	}
	if strings.Count(stderr, "skipping") != 1 {
		t.Fatalf("only the second launcher should be asked: %s", stderr)
	}
}
