/*
 * Mutual Fund Research Agent - Frontend Logic
 *
 * Responsibilities:
 * 1. Submit research questions to the FastAPI backend.
 * 2. Display the agent's final answer.
 * 3. Display LLM interactions and tool execution results.
 * 4. Handle loading states and API errors.
 */

// --------------------------------------------------
// DOM ELEMENT REFERENCES
// --------------------------------------------------

const researchForm = document.getElementById("researchForm");
const researchQuery = document.getElementById("researchQuery");
const researchButton = document.getElementById("researchButton");

const answerContainer = document.getElementById("answer");
const executionTraceContainer = document.getElementById("executionTrace");
const systemStatus = document.getElementById("systemStatus");

const downloadLogButton = document.getElementById("downloadLogButton");

// Store the latest completed research run for Markdown export.
let latestResearchLog = null;

// --------------------------------------------------
// HELPER: DISPLAY TEXT SAFELY
// --------------------------------------------------

function createTextElement(tagName, text, className = "") {
    const element = document.createElement(tagName);

    // Use textContent rather than innerHTML to avoid
    // interpreting API results as executable HTML.
    element.textContent = text;

    if (className) {
        element.className = className;
    }

    return element;
}


// --------------------------------------------------
// HELPER: FORMAT JSON TOOL DETAILS
// --------------------------------------------------

function createDetailsBlock(label, data) {
    const details = document.createElement("details");
    const summary = createTextElement("summary", label);
    const content = createTextElement(
        "pre",
        JSON.stringify(data, null, 2)
    );

    details.appendChild(summary);
    details.appendChild(content);

    return details;
}


// --------------------------------------------------
// DISPLAY FINAL RESEARCH ANSWER
// --------------------------------------------------


// --------------------------------------------------
// DISPLAY FINAL RESEARCH ANSWER
// --------------------------------------------------

function displayAnswer(answer) {
    answerContainer.replaceChildren();

    const answerContent = document.createElement("div");
    answerContent.className = "markdown-content";

    const markdown = answer || "The agent did not return an answer.";

    // Convert Markdown into HTML.
    const renderedHTML = marked.parse(markdown);

    // Sanitize the HTML before inserting it into the page.
    answerContent.innerHTML = DOMPurify.sanitize(renderedHTML);

    // Open external links in a new tab safely.
    answerContent.querySelectorAll("a").forEach((link) => {
        link.target = "_blank";
        link.rel = "noopener noreferrer";
    });

    answerContainer.appendChild(answerContent);
}


// --------------------------------------------------
// DISPLAY CONSOLIDATED AGENT EXECUTION TRACE
// --------------------------------------------------

function displayExecutionTrace(trace) {
    executionTraceContainer.replaceChildren();

    if (!trace || trace.length === 0) {
        executionTraceContainer.appendChild(
            createTextElement("p", "No execution steps recorded.")
        );
        return;
    }

    // Group LLM interactions and tool executions by iteration.
    const iterations = new Map();

    trace.forEach((item) => {
        if (!iterations.has(item.step)) {
            iterations.set(item.step, {
                llm: null,
                tools: []
            });
        }

        const iteration = iterations.get(item.step);

        if (item.type === "llm_response") {
            iteration.llm = item;
        } else if (item.type === "tool_execution") {
            iteration.tools.push(item);
        }
    });

    // Render each iteration as a consolidated card.
    iterations.forEach((iteration, step) => {

        const card = document.createElement("div");
        card.className = "iteration-card";

        card.appendChild(
            createTextElement("h3", `Iteration ${step}`)
        );

        // Display the LLM's tool selection.
        if (iteration.llm) {
            const calls = iteration.llm.function_calls || [];

            if (calls.length > 0) {
                calls.forEach((call) => {
                    card.appendChild(
                        createTextElement(
                            "p",
                            `Gemini requested: ${call.name}`,
                            "trace-tool-name"
                        )
                    );
                });
            } else {
                card.appendChild(
                    createTextElement(
                        "p",
                        "Gemini generated the final response.",
                        "trace-success"
                    )
                );
            }
        }

        // Display each tool execution and its result.
        iteration.tools.forEach((tool) => {

            const hasError = Boolean(tool.result?.error);

            const resultSection = document.createElement("div");
            resultSection.className = "tool-result-section";

            resultSection.appendChild(
                createTextElement(
                    "p",
                    `${tool.tool}: ${
                        hasError
                            ? "Execution failed"
                            : "Executed successfully"
                    }`,
                    hasError ? "trace-error" : "trace-success"
                )
            );

            // Show tool arguments only once.
            resultSection.appendChild(
                createDetailsBlock(
                    "View arguments",
                    tool.arguments
                )
            );

            resultSection.appendChild(
                createDetailsBlock(
                    "View tool result",
                    tool.result
                )
            );

            card.appendChild(resultSection);
        });

        executionTraceContainer.appendChild(card);
    });
}



// --------------------------------------------------
// SUBMIT RESEARCH QUESTION TO FASTAPI
// --------------------------------------------------

async function submitResearch(query) {

    // Update the interface to indicate that research
    // is currently being performed.
    researchButton.disabled = true;
    researchButton.textContent = "Researching...";

    systemStatus.textContent = "Running";

    // Clear any previous run so an old log cannot be downloaded.
    latestResearchLog = null;
    downloadLogButton.disabled = true;

    displayLoadingIndicator();
    executionTraceContainer.replaceChildren();

    try {

        // Send the research question to the backend.
        const response = await fetch("/research", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                query: query
            })
        });

        if (!response.ok) {
            const errorData = await response.json();

            throw new Error(
                errorData.detail || `API error: ${response.status}`
            );
        }

        const result = await response.json();

        // Preserve the actual query, final answer and agent execution trace.
        latestResearchLog = {
            timestamp: new Date().toISOString(),
            query: query,
            answer: result.answer || "",
            executionTrace: result.execution_trace || []
        };

        downloadLogButton.disabled = false;

        // Display the final answer and execution history.
        displayAnswer(result.answer);

        displayExecutionTrace(result.execution_trace);

        systemStatus.textContent = result.error
            ? "Completed with errors"
            : "Completed";

    } catch (error) {

        // Display any API or network error.
        answerContainer.textContent =
            `Unable to complete research: ${error.message}`;

        systemStatus.textContent = "Failed";

    } finally {

        // Restore the research button.
        researchButton.disabled = false;
        researchButton.textContent = "Run Research";
    }
}

// --------------------------------------------------
// DISPLAY RESEARCH LOADING INDICATOR
// --------------------------------------------------

function displayLoadingIndicator() {
    answerContainer.replaceChildren();

    const loader = document.createElement("div");
    loader.className = "research-loader";

    const spinner = document.createElement("div");
    spinner.className = "spinner-circle";

    const loadingText = createTextElement(
        "span",
        "Researching...",
        "spinner-text"
    );

    spinner.appendChild(loadingText);
    loader.appendChild(spinner);

    answerContainer.appendChild(loader);
}

// --------------------------------------------------
// FORM SUBMISSION EVENT
// --------------------------------------------------

researchForm.addEventListener("submit", (event) => {

    event.preventDefault();

    const query = researchQuery.value.trim();

    if (query.length < 5) {
        answerContainer.textContent =
            "Please enter a meaningful research question.";
        return;
    }

    submitResearch(query);
});


// --------------------------------------------------
// EXAMPLE QUESTION BUTTONS
// --------------------------------------------------

document.querySelectorAll(".example-query").forEach((button) => {

    button.addEventListener("click", () => {

        // Place the selected example into the input box.
        researchQuery.value = button.textContent.trim();

        researchQuery.focus();
    });
});

// --------------------------------------------------
// EXPORT AGENT EXECUTION LOG AS MARKDOWN
// --------------------------------------------------

function formatJsonCodeBlock(value) {
    return [
        "```json",
        JSON.stringify(value, null, 2) ?? "null",
        "```"
    ].join("\n");
}


function buildExecutionLogMarkdown(log) {
    const lines = [
        "# Mutual Fund Research Agent — Execution Log",
        "",
        `**Run timestamp:** ${log.timestamp}`,
        "",
        "## Original user query",
        "",
        log.query,
        "",
        "## Agent interaction and tool execution history",
        ""
    ];

    // Preserve the actual sequence of LLM requests and tool executions.
    log.executionTrace.forEach((item) => {

        if (item.type === "llm_response") {

            lines.push(
                `### Iteration ${item.step} — Gemini response`,
                ""
            );

            const calls = item.function_calls || [];

            if (calls.length > 0) {

                calls.forEach((call, index) => {
                    lines.push(
                        `#### Function call ${index + 1}: ${call.name}`,
                        "",
                        formatJsonCodeBlock({
                            name: call.name,
                            id: call.id,
                            arguments: call.arguments || {}
                        }),
                        ""
                    );
                });

            } else {
                lines.push(
                    "Gemini did not request any tools in this iteration.",
                    ""
                );
            }

            if (item.text) {
                lines.push(
                    "**LLM response text:**",
                    "",
                    item.text,
                    ""
                );
            }

        } else if (item.type === "tool_execution") {

            lines.push(
                `### Iteration ${item.step} — Tool: ${item.tool}`,
                "",
                "**Actual tool arguments:**",
                "",
                formatJsonCodeBlock(item.arguments),
                "",
                "**Actual tool result:**",
                "",
                formatJsonCodeBlock(item.result),
                ""
            );
        }
    });

    lines.push(
        "## Final answer",
        "",
        log.answer || "No final answer was returned.",
        ""
    );

    return lines.join("\n");
}


// Handle the execution-log download button.
downloadLogButton.addEventListener("click", () => {

    if (!latestResearchLog) {
        return;
    }

    const markdown = buildExecutionLogMarkdown(
        latestResearchLog
    );

    const blob = new Blob(
        [markdown],
        { type: "text/markdown;charset=utf-8" }
    );

    const downloadUrl = URL.createObjectURL(blob);

    const link = document.createElement("a");

    const timestamp = latestResearchLog.timestamp
        .replace(/[:.]/g, "-");

    link.href = downloadUrl;
    link.download = `mutual-fund-research-${timestamp}.md`;

    document.body.appendChild(link);
    link.click();
    link.remove();

    // Release the temporary download URL.
    setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);
});