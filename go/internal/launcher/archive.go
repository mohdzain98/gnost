package launcher

import (
	"archive/tar"
	"archive/zip"
	"compress/gzip"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"
)

// unpack writes a .zip or .tar.gz into a new folder. No entry may leave that folder.
func unpack(archive, dest string) error {
	if err := os.MkdirAll(dest, 0o755); err != nil {
		return err
	}
	if strings.HasSuffix(archive, ".zip") {
		return unzip(archive, dest)
	}
	return untar(archive, dest)
}

func untar(archive, dest string) error {
	file, err := os.Open(archive)
	if err != nil {
		return err
	}
	defer file.Close()
	zipped, err := gzip.NewReader(file)
	if err != nil {
		return err
	}
	links := map[string]string{} // made at the end, so no file is ever written through one
	for entries := tar.NewReader(zipped); ; {
		entry, err := entries.Next()
		if errors.Is(err, io.EOF) {
			break
		}
		if err != nil {
			return err
		}
		target, err := inside(dest, entry.Name)
		if err != nil {
			return err
		}
		switch entry.Typeflag {
		case tar.TypeDir:
			err = os.MkdirAll(target, 0o755)
		case tar.TypeReg:
			err = write(target, entries, entry.FileInfo().Mode())
		case tar.TypeLink: // a second name of a file that is already unpacked
			var first string
			if first, err = inside(dest, entry.Linkname); err == nil {
				err = os.Link(first, target)
			}
		case tar.TypeSymlink:
			links[target] = entry.Linkname
		default:
			err = fmt.Errorf("unexpected kind of entry: %s", entry.Name)
		}
		if err != nil {
			return err
		}
	}
	return link(dest, links)
}

// link makes the symbolic links of an archive (Python.framework on macOS has some).
func link(dest string, links map[string]string) error {
	for path, to := range links {
		folder, err := filepath.Rel(dest, filepath.Dir(path))
		if err != nil {
			return err
		}
		if rooted(to) || !filepath.IsLocal(filepath.Join(folder, to)) {
			return fmt.Errorf("unsafe link in the archive: %s", to)
		}
		if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
			return err
		}
		if err := os.Symlink(to, path); err != nil {
			return err
		}
	}
	return nil
}

// rooted reports whether a link starts at the root of a disk. On Windows, IsAbs is false for "/etc"
// and "C:etc", which still leave the folder.
func rooted(to string) bool {
	return filepath.VolumeName(to) != "" || strings.HasPrefix(filepath.ToSlash(to), "/")
}

func unzip(archive, dest string) error {
	entries, err := zip.OpenReader(archive)
	if err != nil {
		return err
	}
	defer entries.Close()
	for _, entry := range entries.File {
		if err := unzipEntry(entry, dest); err != nil {
			return err
		}
	}
	return nil
}

func unzipEntry(entry *zip.File, dest string) error {
	target, err := inside(dest, entry.Name)
	if err != nil {
		return err
	}
	if entry.FileInfo().IsDir() {
		return os.MkdirAll(target, 0o755)
	}
	if !entry.Mode().IsRegular() {
		return fmt.Errorf("unexpected kind of entry: %s", entry.Name)
	}
	content, err := entry.Open()
	if err != nil {
		return err
	}
	defer content.Close()
	return write(target, content, entry.Mode())
}

// inside is the path of an entry in the folder, or an error when it would be outside.
func inside(dest, name string) (string, error) {
	local := filepath.FromSlash(name)
	if !filepath.IsLocal(local) {
		return "", fmt.Errorf("unsafe path in the archive: %s", name)
	}
	return filepath.Join(dest, local), nil
}

func write(path string, content io.Reader, mode os.FileMode) error {
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return err
	}
	file, err := os.OpenFile(path, os.O_CREATE|os.O_EXCL|os.O_WRONLY, mode.Perm()|0o600)
	if err != nil {
		return err
	}
	_, err = io.Copy(file, content)
	if closed := file.Close(); err == nil {
		err = closed
	}
	return err
}
