package io.github.mohdzain98.gnost;

import java.util.List;
import org.apache.maven.plugins.annotations.Mojo;
import org.apache.maven.plugins.annotations.Parameter;

/** Lists the agent CLIs, chooses one or turns it off (gnost agent). */
@Mojo(name = "agent", requiresProject = false, aggregator = true, threadSafe = true)
public class AgentMojo extends AbstractGnostMojo {

    /** list (default), use or off. */
    @Parameter(property = "gnost.action", defaultValue = "list")
    String action;

    /** The agent for use: claude, codex or gemini. */
    @Parameter(property = "gnost.name")
    String name;

    /** Agree to the consent text without being asked (a build cannot answer). */
    @Parameter(property = "gnost.yes", defaultValue = "false")
    boolean yes;

    @Override
    String subcommand() {
        return "agent";
    }

    @Override
    void addArguments(List<String> cmd) {
        cmd.add(action == null ? "list" : action);
        if (name != null && !name.isEmpty()) {
            cmd.add(name);
        }
    }

    @Override
    void addOptions(List<String> cmd) {
        flag(cmd, yes, "--yes");
    }
}
