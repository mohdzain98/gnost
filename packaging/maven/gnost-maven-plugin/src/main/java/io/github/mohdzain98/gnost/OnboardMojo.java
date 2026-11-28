package io.github.mohdzain98.gnost;

import java.util.List;
import org.apache.maven.plugins.annotations.Mojo;
import org.apache.maven.plugins.annotations.Parameter;

/** Writes onboarding docs and flow diagrams (gnost onboard). Output goes in docs/. */
@Mojo(name = "onboard", requiresProject = false, aggregator = true, threadSafe = true)
public class OnboardMojo extends RepositoryMojo {

    /** Write only the Mermaid flow diagram. */
    @Parameter(property = "gnost.mermaid", defaultValue = "false")
    boolean mermaid;

    /** Draw the diagram as Entry, Core and Leaf layers. */
    @Parameter(property = "gnost.layered", defaultValue = "false")
    boolean layered;

    /** Add an onboarding link to README.md. */
    @Parameter(property = "gnost.inject", defaultValue = "false")
    boolean inject;

    /** Also write the 3D view of the flow (.gnost/flow-3d.html). */
    @Parameter(property = "gnost.threeD", defaultValue = "false")
    boolean threeD;

    /** Write the project map (.gnost/mindmap.svg) without changing any README. */
    @Parameter(property = "gnost.mindmap", defaultValue = "false")
    boolean mindmap;

    /** Write the project map and put it at the end of README.md. */
    @Parameter(property = "gnost.injectMindmap", defaultValue = "false")
    boolean injectMindmap;

    /** Format of the project map: svg (default) or mermaid. */
    @Parameter(property = "gnost.mindmapFormat")
    String mindmapFormat;

    /** Show a progress bar. */
    @Parameter(property = "gnost.progress", defaultValue = "false")
    boolean progress;

    /** Never show the progress bar. */
    @Parameter(property = "gnost.noProgress", defaultValue = "false")
    boolean noProgress;

    /** Write only the insights JSON. */
    @Parameter(property = "gnost.insightsOnly", defaultValue = "false")
    boolean insightsOnly;

    /** Limit the flow depth. */
    @Parameter(property = "gnost.depth")
    Integer depth;

    /** Largest diagram to draw file by file. */
    @Parameter(property = "gnost.maxEdges")
    Integer maxEdges;

    /** Group diagrams by folder, this many levels deep. */
    @Parameter(property = "gnost.collapse")
    Integer collapse;

    /** Also write insights JSON: "true" for the default file, or a file name. */
    @Parameter(property = "gnost.json")
    String json;

    @Override
    String subcommand() {
        return "onboard";
    }

    @Override
    void addOptions(List<String> cmd) {
        super.addOptions(cmd);
        flag(cmd, mermaid, "--mermaid");
        flag(cmd, layered, "--layered");
        flag(cmd, inject, "--inject");
        flag(cmd, threeD, "--3d");
        flag(cmd, mindmap, "--mindmap");
        flag(cmd, injectMindmap, "--inject-mindmap");
        option(cmd, mindmapFormat, "--mindmap-format");
        flag(cmd, progress, "--progress");
        flag(cmd, noProgress, "--no-progress");
        flag(cmd, insightsOnly, "--insights-only");
        option(cmd, depth, "--depth");
        option(cmd, maxEdges, "--max-edges");
        option(cmd, collapse, "--collapse");
        if (json != null) {
            cmd.add("--json");
            if (!json.isEmpty() && !"true".equalsIgnoreCase(json)) {
                cmd.add(json);
            }
        }
    }
}
