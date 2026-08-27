const form = document.getElementById("researchForm");
const topicInput = document.getElementById("topicInput");
const researchButton = document.getElementById("researchButton");
const charCount = document.getElementById("charCount");

const progressSection = document.getElementById("progressSection");
const resultSection = document.getElementById("resultSection");
const errorSection = document.getElementById("errorSection");

const progressBar = document.getElementById("progressBar");
const progressPercent = document.getElementById("progressPercent");
const progressMessage = document.getElementById("progressMessage");

const resultTitle = document.getElementById("resultTitle");
const scoreValue = document.getElementById("scoreValue");
const revisionBadge = document.getElementById("revisionBadge");
const reportContent = document.getElementById("reportContent");
const feedbackContent = document.getElementById("feedbackContent");
const errorMessage = document.getElementById("errorMessage");

const copyButton = document.getElementById("copyButton");
const newResearchButton = document.getElementById("newResearchButton");

let lastReportText = "";
let researchRunning = false;


// ============================================================
// CHARACTER COUNTER
// ============================================================

topicInput.addEventListener("input", () => {
    charCount.textContent =
        `${topicInput.value.length} / 500`;
});


// ============================================================
// PROGRESS
// ============================================================

function setProgress(percent, message, stage) {

    progressBar.style.width =
        `${percent}%`;

    progressPercent.textContent =
        `${percent}%`;

    progressMessage.textContent =
        message;

    const stageMap = {
        search: 1,
        read: 2,
        write: 3,
        review: 4,
        revise: 4,
        complete: 4
    };

    const activeStep =
        stageMap[stage] || 1;

    document
        .querySelectorAll(".workflow-step")
        .forEach(step => {

            const number =
                Number(step.dataset.step);

            step.classList.toggle(
                "active",
                number === activeStep
            );

            step.classList.toggle(
                "done",
                number < activeStep
            );
        });

    progressMessage
        .animate(
            [
                {
                    opacity: 0.55,
                    transform: "translateY(3px)"
                },
                {
                    opacity: 1,
                    transform: "translateY(0)"
                }
            ],
            {
                duration: 300,
                easing: "ease-out"
            }
        );
}


// ============================================================
// SHOW PROGRESS
// ============================================================

function showProgress() {

    progressSection
        .classList
        .remove("hidden");

    resultSection
        .classList
        .add("hidden");

    errorSection
        .classList
        .add("hidden");

    setProgress(
        0,
        "Connecting to the research pipeline…",
        "search"
    );
}


// ============================================================
// ESCAPE HTML
// ============================================================

function escapeHtml(value) {

    return value
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}


// ============================================================
// MARKDOWN RENDERER
// ============================================================

function renderMarkdown(markdown) {

    let text =
        escapeHtml(markdown);


    // Markdown links
    text = text.replace(
        /\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g,
        '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>'
    );


    // Bare URLs
    text = text.replace(
        /(^|\s)(https?:\/\/[^\s<]+)/g,
        '$1<a href="$2" target="_blank" rel="noopener noreferrer">$2</a>'
    );


    // Headings
    text = text.replace(
        /^### (.+)$/gm,
        "<h3>$1</h3>"
    );

    text = text.replace(
        /^## (.+)$/gm,
        "<h2>$1</h2>"
    );

    text = text.replace(
        /^# (.+)$/gm,
        "<h1>$1</h1>"
    );


    // Bold
    text = text.replace(
        /\*\*(.+?)\*\*/g,
        "<strong>$1</strong>"
    );


    // Bullet lists
    text = text.replace(
        /(?:^|\n)(?:- (.+)(?:\n|$))+/g,
        block => {

            const items =
                block
                    .trim()
                    .split("\n")
                    .filter(
                        line =>
                            line.startsWith("- ")
                    )
                    .map(
                        line =>
                            `<li>${line.slice(2)}</li>`
                    )
                    .join("");

            return `
                <ul>${items}</ul>
            `;
        }
    );


    // Paragraphs
    const blocks =
        text
            .split(/\n{2,}/)
            .map(block => block.trim())
            .filter(Boolean)
            .map(block => {

                if (
                    block.startsWith("<h1>") ||
                    block.startsWith("<h2>") ||
                    block.startsWith("<h3>") ||
                    block.startsWith("<ul>")
                ) {
                    return block;
                }

                return `
                    <p>
                        ${block.replace(
                            /\n/g,
                            "<br>"
                        )}
                    </p>
                `;
            });

    return blocks.join("\n");
}


// ============================================================
// SSE STREAM READER
// ============================================================

async function readSSEStream(response) {

    if (!response.body) {
        throw new Error(
            "Streaming is not supported by this browser."
        );
    }


    const reader =
        response.body.getReader();

    const decoder =
        new TextDecoder("utf-8");

    let buffer = "";


    while (true) {

        const {
            value,
            done
        } = await reader.read();


        if (done) {
            break;
        }


        buffer += decoder.decode(
            value,
            {
                stream: true
            }
        );


        // SSE event separator
        const events =
            buffer.split(
                /\r?\n\r?\n/
            );


        // Keep incomplete event
        buffer =
            events.pop() || "";


        for (const eventBlock of events) {

            if (!eventBlock.trim()) {
                continue;
            }


            let eventName =
                "message";

            const dataLines = [];


            for (
                const line
                of eventBlock.split(/\r?\n/)
            ) {

                if (
                    line.startsWith("event:")
                ) {

                    eventName =
                        line
                            .substring(6)
                            .trim();
                }


                else if (
                    line.startsWith("data:")
                ) {

                    dataLines.push(
                        line
                            .substring(5)
                            .trim()
                    );
                }
            }


            if (!dataLines.length) {
                continue;
            }


            const dataText =
                dataLines.join("\n");


            console.log(
                "SSE:",
                eventName,
                dataText
            );


            let data;


            try {

                data =
                    JSON.parse(
                        dataText
                    );

            } catch (error) {

                console.error(
                    "Invalid SSE JSON:",
                    dataText,
                    error
                );

                continue;
            }


            // ------------------------------------------------
            // PROGRESS
            // ------------------------------------------------

            if (
                eventName === "progress"
            ) {

                setProgress(
                    data.percent,
                    data.message,
                    data.stage
                );
            }


            // ------------------------------------------------
            // COMPLETE
            // ------------------------------------------------

            else if (
                eventName === "complete"
            ) {

                displayResult(data);
            }


            // ------------------------------------------------
            // ERROR
            // ------------------------------------------------

            else if (
                eventName === "error"
            ) {

                throw new Error(
                    data.message ||
                    "Research failed."
                );
            }
        }
    }
}


// ============================================================
// SUBMIT
// ============================================================

form.addEventListener(
    "submit",
    async event => {

        event.preventDefault();


        if (researchRunning) {
            return;
        }


        const topic =
            topicInput.value.trim();


        if (!topic) {

            topicInput.focus();

            return;
        }


        researchRunning = true;


        researchButton
            .classList
            .add("loading");


        researchButton
            .querySelector(".button-text")
            .textContent =
                "Researching";


        showProgress();


        try {

            console.log(
                "Starting research request..."
            );


            // IMPORTANT:
            // Relative URL means same port/origin.
            const response =
                await fetch(
                    "/research/stream",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json",

                            "Accept":
                                "text/event-stream"
                        },

                        body: JSON.stringify({
                            topic
                        })
                    }
                );


            console.log(
                "Response status:",
                response.status
            );


            console.log(
                "Response type:",
                response.headers.get(
                    "content-type"
                )
            );


            if (!response.ok) {

                let message =
                    `Server returned HTTP ${response.status}`;


                try {

                    const contentType =
                        response.headers.get(
                            "content-type"
                        ) || "";


                    if (
                        contentType.includes(
                            "application/json"
                        )
                    ) {

                        const data =
                            await response.json();

                        message =
                            data.detail ||
                            message;

                    } else {

                        const text =
                            await response.text();

                        if (text) {
                            message = text;
                        }
                    }

                } catch (error) {

                    console.error(
                        "Error reading server response:",
                        error
                    );
                }


                throw new Error(
                    message
                );
            }


            await readSSEStream(
                response
            );

        } catch (error) {

            console.error(
                "Research request error:",
                error
            );


            progressSection
                .classList
                .add("hidden");


            errorSection
                .classList
                .remove("hidden");


            errorMessage.textContent =
                error.message ||
                "Unknown error occurred.";

        } finally {

            researchRunning = false;


            researchButton
                .classList
                .remove("loading");


            researchButton
                .querySelector(".button-text")
                .textContent =
                    "Start research";
        }
    }
);


// ============================================================
// DISPLAY RESULT
// ============================================================

function displayResult(data) {

    setProgress(
        100,
        "Research complete — your report is ready.",
        "complete"
    );


    document
        .querySelectorAll(
            ".workflow-step"
        )
        .forEach(step => {

            step.classList.remove(
                "active"
            );

            step.classList.add(
                "done"
            );
        });


    resultSection
        .classList
        .remove("hidden");


    resultTitle.textContent =
        data.topic ||
        "Research Report";


    scoreValue.textContent =
        data.score ??
        "—";


    const revisions =
        Number(
            data.revisions ?? 0
        );


    revisionBadge.textContent =
        revisions === 1
            ? "1 revision"
            : `${revisions} revisions`;


    lastReportText =
        data.report || "";


    reportContent.innerHTML =
        renderMarkdown(
            lastReportText
        );


    feedbackContent.textContent =
        data.feedback ||
        "No critic feedback available.";


    setTimeout(() => {

        resultSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    }, 250);
}


// ============================================================
// COPY
// ============================================================

copyButton.addEventListener(
    "click",
    async () => {

        if (!lastReportText) {
            return;
        }


        try {

            await navigator
                .clipboard
                .writeText(
                    lastReportText
                );


            const original =
                copyButton.textContent;


            copyButton.textContent =
                "Copied ✓";


            setTimeout(() => {

                copyButton.textContent =
                    original;

            }, 1600);

        } catch (error) {

            console.error(
                "Copy failed:",
                error
            );


            copyButton.textContent =
                "Copy failed";


            setTimeout(() => {

                copyButton.textContent =
                    "Copy report";

            }, 1600);
        }
    }
);


// ============================================================
// NEW RESEARCH
// ============================================================

newResearchButton.addEventListener(
    "click",
    () => {

        resultSection
            .classList
            .add("hidden");

        errorSection
            .classList
            .add("hidden");

        progressSection
            .classList
            .add("hidden");


        topicInput.value = "";

        charCount.textContent =
            "0 / 500";


        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });


        setTimeout(() => {
            topicInput.focus();
        }, 400);
    }
);
