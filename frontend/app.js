document.addEventListener('DOMContentLoaded', function () {
    const modeSelect = document.getElementById('mode');
    const promptInput = document.getElementById('prompt');
    const runBtn = document.getElementById('run-btn');
    const outputArea = document.getElementById('markdown-output');
    const diagramArea = document.getElementById('diagram-output');
    const copyBtn = document.getElementById('copy-btn');
    const exportBtn = document.getElementById('export-pdf-btn');
    const themeToggle = document.getElementById('theme-toggle');
    const sidebar = document.getElementById('saved-list');
    let currentDesign = "";
    let currentDiagram = "";
    let interviewStep = 1;
    let lastInterviewQ = "";

    const API_BASE = "http://localhost:8000";

    function renderMarkdown(md) {
        // Simple markdown render (headings, bold, italics, code, lists, only for demo)
        return md
            .replace(/## (.*)/g, "<h3>$1</h3>")
            .replace(/# (.*)/g, "<h2>$1</h2>")
            .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
            .replace(/\*(.*?)\*/g, "<em>$1</em>")
            .replace(/`([^`]+?)`/g, "<code>$1</code>")
            .replace(/^\s*-\s(.*)$/gm, "<li>$1</li>")
            .replace(/\n/g, "<br>");
    }

    async function callApi(endpoint, payload, method = "POST") {
        const res = await fetch(API_BASE + endpoint, {
            method,
            headers: { "Content-Type": "application/json" },
            body: method === "GET" ? undefined : JSON.stringify(payload)
        });
        return res.json();
    }

    async function handleRun() {
        outputArea.innerHTML = '<em>Processing...</em>';
        diagramArea.innerHTML = "";
        let mode = modeSelect.value;
        let input = promptInput.value.trim();
        try {
            if (mode === "generate") {
                const data = await callApi("/design", { prompt: input });
                outputArea.innerHTML = renderMarkdown(data.markdown);
                currentDesign = data.markdown;
            } else if (mode === "critique") {
                const data = await callApi("/critique", { design: input || currentDesign });
                outputArea.innerHTML = renderMarkdown(data.markdown);
            } else if (mode === "diagram") {
                const data = await callApi("/diagram", { design: input || currentDesign });
                diagramArea.textContent = data.diagram;
                currentDiagram = data.diagram;
            } else if (mode === "compare") {
                const [a, b] = input.split('===') // use === as split for two designs
                const data = await callApi("/compare", { designA: a || "", designB: b || "" });
                outputArea.innerHTML = renderMarkdown(data.markdown);
            } else if (mode === "followup") {
                const data = await callApi("/followup", { design: currentDesign, question: input });
                outputArea.innerHTML = renderMarkdown(data.markdown);
            }
            else if (mode === "scoring") {
                const data = await callApi("/scoring", { design: input || currentDesign });
                let html = "<h3>Scoring Breakdown</h3><table><tr><th>Criteria</th><th>Score</th><th>Reason</th></tr>";
                for (const [k, v] of Object.entries(data.scores)) {
                    html += `<tr><td>${k}</td><td>${v.score}</td><td>${v.reason}</td></tr>`;
                }
                html += "</table>";
                outputArea.innerHTML = html;
            }
            else if (mode === "interview") {
                if (interviewStep === 1) {
                    const data = await callApi("/interview", { design: currentDesign, step: 1 });
                    outputArea.innerHTML = renderMarkdown(data.markdown) + `
                        <div style="margin-top:10px">
                            <input type="text" id="interview-answer" style="width:60%;padding:4px" placeholder="Type your answer here..."/>
                            <button id="submit-answer-btn" style="margin-left:7px">Submit Answer</button>
                        </div>`;
                    lastInterviewQ = data.markdown;
                    setTimeout(() => {
                        const btn = document.getElementById('submit-answer-btn');
                        if (btn) {
                            btn.onclick = async () => {
                                const ans = document.getElementById('interview-answer').value;
                                interviewStep = 2;
                                const res2 = await callApi("/interview", {
                                    design: currentDesign,
                                    step: 2,
                                    answer: ans,
                                    prev_question: lastInterviewQ
                                });
                                outputArea.innerHTML = renderMarkdown(res2.markdown);
                                interviewStep = 1;
                            }
                        }
                    }, 0);
                } else {
                    // not used; controlled above
                }
            }
            else if (mode === "lld") {
                const data = await callApi("/lld", { design: input || currentDesign });
                outputArea.innerHTML = "<h3>Class Diagram</h3><pre><code>"+data.class_diagram+"</code></pre>"
                    + "<h3>Sequence Diagram</h3><pre><code>"+data.sequence_diagram+"</code></pre>"
                    + "<h3>Summary</h3><p>"+data.summary+"</p>";
            }
            else if (mode === "resume") {
                const data = await callApi("/resume", { design: input || currentDesign });
                outputArea.innerHTML = "<h3>Resume Bullet</h3><p>"+data.bullet+"</p>";
            }
            // More modes handled later
        } catch (e) {
            outputArea.innerHTML = "<span style='color:red'>Error: " + e + "</span>";
            diagramArea.innerHTML = "";
        }
        loadSavedNames();
    }

    async function loadSavedNames() {
        // Loads all saved designs from backend and populates the sidebar as list
        try {
            const res = await fetch(API_BASE + "/list");
            const list = await res.json();
            sidebar.innerHTML = "";
            list.forEach((item, i) => {
                let li = document.createElement("li");
                li.textContent = `${item.title}`;
                li.style.cursor = "pointer";
                li.onclick = () => {
                    promptInput.value = item.markdown;
                    outputArea.innerHTML = renderMarkdown(item.markdown);
                };
                sidebar.appendChild(li);
            });
        } catch {}
    }

    runBtn.addEventListener('click', handleRun);

    copyBtn.addEventListener('click', () => {
        const text = outputArea.innerText;
        navigator.clipboard.writeText(text);
    });

    themeToggle.addEventListener('click', () => {
        document.body.classList.toggle('dark-theme');
    });

    // Export PDF 
    exportBtn.addEventListener('click', async () => {
        outputArea.innerHTML = "<em>Exporting PDF...</em>";
        try {
            const res = await fetch(API_BASE + "/export_pdf", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ markdown: currentDesign, diagram: diagramArea.textContent })
            });
            const blob = await res.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.style.display = "none";
            a.href = url;
            a.download = "system_design.pdf";
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            outputArea.innerHTML = "<em>PDF downloaded.</em>";
        } catch (e) {
            outputArea.innerHTML = "<span style='color:red'>Export failed: " + e + "</span>";
        }
    });

    loadSavedNames();
});
