package launcher

import (
	"fmt"
	"regexp"
	"runtime/debug"
	"strings"
)

var (
	// A tag of this module. A pseudo-version, "(devel)" and "+dirty" name no release.
	releaseTag = regexp.MustCompile(`^v\d+\.\d+\.\d+$`)
	// What GNOST_VERSION may hold. It becomes part of a URL and of a folder name.
	releaseVersion = regexp.MustCompile(`^\d+\.\d+\.\d+(?:rc\d+)?$`)
)

// buildVersion is the module version that Go wrote into this program.
func buildVersion() string {
	info, ok := debug.ReadBuildInfo()
	if !ok {
		return ""
	}
	return info.Main.Version
}

// wantedVersion is the gnost release to run. An installed launcher runs its own version, so a pinned
// one stays pinned; GNOST_VERSION is for local builds. Empty means any gnost on the PATH.
func wantedVersion(build, override string) (string, error) {
	if releaseTag.MatchString(build) {
		return strings.TrimPrefix(build, "v"), nil
	}
	if override == "" {
		return "", nil
	}
	version := strings.TrimPrefix(override, "v")
	if !releaseVersion.MatchString(version) {
		return "", fmt.Errorf("GNOST_VERSION=%q is not a version such as 0.12.0", override)
	}
	return version, nil
}
