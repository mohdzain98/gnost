package io.github.mohdzain98.gnost;

import java.util.List;
import org.apache.maven.plugins.annotations.Mojo;
import org.apache.maven.plugins.annotations.Parameter;

/** Writes the skills that tell coding agents how to work in this project (gnost skill). */
@Mojo(name = "skill", requiresProject = false, aggregator = true, threadSafe = true)
public class SkillMojo extends AbstractGnostMojo {

    /** Which skill to write: quality, project, style or all (default: all). */
    @Parameter(property = "gnost.kind")
    String kind;

    /** Comma-separated targets: claude-skills and agents-skills (default; agent-skills is the old name of claude-skills), claude-rules, cursor, agents-md, copilot or all. */
    @Parameter(property = "gnost.writer")
    String writer;

    /** Comma-separated languages to cover: python, javascript, typescript, java, go (default: those found). */
    @Parameter(property = "gnost.language")
    String language;

    /** Show what would be written and write nothing. */
    @Parameter(property = "gnost.dryRun", defaultValue = "false")
    boolean dryRun;

    /** Write the style skill to your home folder, for every project (with kind style). */
    @Parameter(property = "gnost.user", defaultValue = "false")
    boolean user;

    /** Reword the skills with this agent (claude, codex or gemini); the answer is checked. */
    @Parameter(property = "gnost.agent")
    String agent;

    @Override
    String subcommand() {
        return "skill";
    }

    @Override
    void addOptions(List<String> cmd) {
        option(cmd, kind, "--kind");
        flag(cmd, dryRun, "--dry-run");
        flag(cmd, user, "--user");
        option(cmd, agent, "--agent");
        repeat(cmd, writer, "--writer");
        repeat(cmd, language, "--language");
    }

    /** One option per comma-separated value. */
    private static void repeat(List<String> cmd, String values, String name) {
        if (values == null) {
            return;
        }
        for (String value : values.split(",")) {
            if (!value.trim().isEmpty()) {
                option(cmd, value.trim(), name);
            }
        }
    }
}
