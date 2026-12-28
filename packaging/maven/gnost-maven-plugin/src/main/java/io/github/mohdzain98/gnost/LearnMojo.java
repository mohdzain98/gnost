package io.github.mohdzain98.gnost;

import java.util.List;
import org.apache.maven.plugins.annotations.Mojo;
import org.apache.maven.plugins.annotations.Parameter;

/** Learns the coding style of a repository and keeps only its counts (gnost learn). */
@Mojo(name = "learn", requiresProject = false, aggregator = true, threadSafe = true)
public class LearnMojo extends RepositoryMojo {

    /** Keep it as a reference under this name, not as your own style. */
    @Parameter(property = "gnost.as")
    String as;

    /** Keep it as a repository you follow: its style is merged into your own. */
    @Parameter(property = "gnost.blend", defaultValue = "false")
    boolean blend;

    /** List what was learned and learn nothing. */
    @Parameter(property = "gnost.list", defaultValue = "false")
    boolean list;

    /** Forget the profile with this name. */
    @Parameter(property = "gnost.forget")
    String forget;

    /** Show the agent patterns kept for the profile with this name, numbered. */
    @Parameter(property = "gnost.patterns")
    String patterns;

    /** With patterns: remove the pattern with this number. */
    @Parameter(property = "gnost.remove")
    Integer remove;

    /** With an agent: list the files that would be sent, and send and save nothing. */
    @Parameter(property = "gnost.dryRun", defaultValue = "false")
    boolean dryRun;

    /** Also ask this agent (claude, codex or gemini) for patterns the numbers miss. */
    @Parameter(property = "gnost.agent")
    String agent;

    /** Do not use the agent, even when .gnost.toml has [learn] agent = true. */
    @Parameter(property = "gnost.noAgent", defaultValue = "false")
    boolean noAgent;

    /** With an agent: how many representative files to send. */
    @Parameter(property = "gnost.maxFiles")
    Integer maxFiles;

    @Override
    String subcommand() {
        return "learn";
    }

    @Override
    void addOptions(List<String> cmd) {
        super.addOptions(cmd);
        option(cmd, as, "--as");
        flag(cmd, blend, "--blend");
        flag(cmd, list, "--list");
        option(cmd, forget, "--forget");
        option(cmd, patterns, "--patterns");
        option(cmd, remove, "--remove");
        option(cmd, agent, "--agent");
        flag(cmd, dryRun, "--dry-run");
        flag(cmd, noAgent, "--no-agent");
        option(cmd, maxFiles == null ? null : String.valueOf(maxFiles), "--max-files");
    }
}
