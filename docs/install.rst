Install
=======

GNOST ships through the package managers of the languages it analyzes.
Pick the channel you already use.

.. tab-set::

   .. tab-item:: pip / uv

      Needs Python 3.9 or newer. The wheel carries a compiled Rust core for Linux (glibc on x86_64 and ARM, musl on x86_64) and
      macOS 11 or newer on 64-bit x86 or ARM, and for Windows on x64. On another platform pip builds it from source, which
      needs `Rust <https://rustup.rs>`_; or use the npm or Docker channel instead. GNOST reads every file with
      this core, so it does not run without it.

      .. code-block:: bash

         pip install gnost
         gnost onboard .

      Without installing into a project:

      .. code-block:: bash

         uvx gnost onboard .
         pipx run gnost onboard .

   .. tab-item:: npm

      Needs Node 18 or newer. **No Python needed**: the package carries a
      standalone binary for macOS 11 or newer (Apple silicon), Linux (x86_64) and Windows (x86_64).

      .. code-block:: bash

         npx gnost-cli onboard .
         npm install --global gnost-cli    # then: gnost onboard .
         npm install --save-dev gnost-cli  # then use it in a package.json script

      Do not install with ``--no-optional``: the binary comes in an optional
      platform package.

   .. tab-item:: Docker

      No Python or Node needed. Mount the project at ``/repo``:

      .. code-block:: bash

         docker run --rm --user "$(id -u):$(id -g)" -v "$PWD":/repo \
           ghcr.io/mohdzain98/gnost onboard /repo

      Use the same ``--user`` option so the files it writes belong to you.

   .. tab-item:: Maven

      Needs Java 8 or newer and Maven 3.6.3 or newer, and plugin version 0.5.3 or newer.
      **No Python or Node needed.** The plugin is small. It looks for ``gnost`` in this
      order:

      1. ``-Dgnost.binary=/path/to/gnost``, if you set it.
      2. A ``gnost`` on your ``PATH`` (from ``pip``, ``pipx`` or ``npm``) **of the same
         version as the plugin**. A different version is ignored, with a warning.
      3. A copy in ``~/.gnost``. The first time, the plugin downloads the standalone
         binary for your machine (macOS Apple silicon, Linux x86_64, Windows x86_64) from
         the GitHub Release of the same version, checks its SHA-256 against the value
         built into the plugin, and keeps it there.

      Run it without editing your ``pom.xml``:

      .. code-block:: bash

         mvn io.github.mohdzain98:gnost-maven-plugin:0.12.0:onboard

      Or add the plugin once and use the short form:

      .. code-block:: xml

         <plugin>
           <groupId>io.github.mohdzain98</groupId>
           <artifactId>gnost-maven-plugin</artifactId>
           <version>0.12.0</version>
         </plugin>

      .. code-block:: bash

         mvn gnost:onboard
         mvn gnost:analyze -Dgnost.out=true
         mvn gnost:summary
         mvn gnost:help

      Options are ``-Dgnost.*`` properties that mirror the command-line flags, for
      example ``-Dgnost.mermaid=true``, ``-Dgnost.depth=2``, ``-Dgnost.out=true``.
      Use ``-Dgnost.path=DIR`` to scan another folder and ``-Dgnost.args="..."`` to
      pass any other flag. Output is written to the project folder (``docs/``), not
      ``target/``. Every run prints the cache folder, the exact ``gnost`` command with its
      working directory, and the files it wrote.

      If your network can only reach Maven Central, the download fails with a message
      that tells you to install gnost where Maven can find it (``pipx install gnost`` or
      ``npm install --global gnost-cli``). A company mirror of the release files can be
      used with ``-Dgnost.downloadUrl=https://mirror.example.com/gnost/0.5.3``.

   .. tab-item:: Go

      Needs Go 1.21 or newer, and GNOST 0.12.0 or newer. **No Python or Node needed.** This installs a small launcher
      named ``gnost``:

      .. code-block:: bash

         go install github.com/mohdzain98/gnost/go/cmd/gnost@latest
         gnost onboard .

      Or pin it in a project, with Go 1.24 or newer:

      .. code-block:: bash

         go get -tool github.com/mohdzain98/gnost/go/cmd/gnost@latest
         go tool gnost onboard .

      The launcher uses a ``gnost`` on your ``PATH`` of the same version, or a copy in ``~/.gnost``. The first time, it
      downloads the standalone binary for your machine (macOS Apple silicon, Linux x86_64, Windows x86_64) from the
      GitHub Release of its version and checks it against the ``SHA256SUMS`` of that release. Set ``GNOST_VERBOSE=1`` to see
      which program it uses.

      The long name is typed only once: after ``go install`` the command is ``gnost``. Go has no shorter name for a
      package, because the name is the address of the repository.

      To run it once without installing anything (like ``uvx`` and ``npx``), use ``go run``:

      .. code-block:: bash

         go run github.com/mohdzain98/gnost/go/cmd/gnost@latest onboard .
         go run github.com/mohdzain98/gnost/go/cmd/gnost@v0.12.0 onboard .     # a fixed version

      Go builds the launcher once and keeps it, but it asks the Go proxy on every run (about two seconds, and it needs
      the network, also for a fixed version). ``go run`` also reports any exit code other than 0 as 1 (with
      ``exit status N`` on stderr), so a CI step that relies on the exit code of ``gnost analyze`` (3 when the score gate
      fails) should use the installed ``gnost``. If you want to use ``go run`` every day, an alias hides the length:

      .. code-block:: bash

         alias gnost='go run github.com/mohdzain98/gnost/go/cmd/gnost@latest'

      For other one-off runs, ``npx gnost-cli onboard .`` or ``uvx gnost onboard .`` is shorter.

Gradle is planned for later. Use Docker, ``uvx`` or ``npx`` in Gradle projects meanwhile.

The standalone binaries (npm, and the one the Maven plugin and the Go launcher download) need a Linux with glibc 2.35 or newer
(Ubuntu 22.04, Debian 12 or newer). On older systems use Docker, or ``pip`` / ``uvx``.

Which channel should I use?
---------------------------

* You have Python: ``pip install gnost`` or ``uvx gnost``.
* You work in JavaScript or TypeScript: ``npx gnost-cli``.
* You work in Java: ``mvn gnost:onboard`` (the Maven plugin).
* You work in Go: ``go install github.com/mohdzain98/gnost/go/cmd/gnost@latest``.
* You want nothing installed, or a CI job: the Docker image.

First run
---------

``gnost onboard`` writes one folder into your project: ``.gnost/`` (the guide, diagrams, JSON and the explorer page).
``gnost analyze`` runs bandit, radon, mypy and ruff for you; the binary and the
Docker image already carry them. ``jscpd`` (duplicate code) is optional and is
used only if it is on your ``PATH``.

``gnost open`` writes a self-contained HTML page and opens it. The page works
offline and can be sent as a file.

The rotating project-map GIF (``onboard --inject-mindmap --mindmap-format gif``) needs Pillow, an optional
extra: ``pip install "gnost[media]"`` or ``uvx --from "gnost[media]" gnost onboard .``. The binaries (npm,
Maven) and the Docker image already include it.

Binaries and security prompts
-----------------------------

The binaries are not code-signed. For that reason they are not offered as
direct downloads; the npm and Docker channels avoid the browser download
warnings of macOS and Windows. If you still download an archive from the
GitHub Release, compare it with ``SHA256SUMS``.
