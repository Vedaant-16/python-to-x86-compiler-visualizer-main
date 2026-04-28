async function compileCode() {
  const code = document.getElementById("codeInput").value.trim();

  if (!code) {
    alert("Please enter Python code first.");
    return;
  }

  setLoadingState();

  try {
    const res = await fetch("/compile", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ code })
    });

    const data = await res.json();

    if (!data.success) {
      setText("tokensOutput", data.error || "Error: Unable to compile code.");
      setText("parseOutput", "No output yet...");
      setText("parseTreeOutput", "No output yet...");
      setText("semanticOutput", "No output yet...");
      setText("tacOutput", "No output yet...");
      setText("optimizedTacOutput", "No output yet...");
      setText("optLogOutput", "No output yet...");
      setText("assemblyOutput", "No output yet...");
      return;
    }

    setText("tokensOutput", formatOutput(data.tokens));
    setText("parseOutput", formatOutput(data.parsed));
    setText("parseTreeOutput", formatOutput(data.parse_tree));
    setText("semanticOutput", formatOutput(data.semantic));
    setText("tacOutput", formatOutput(data.tac));
    setText("optimizedTacOutput", formatOutput(data.optimized_tac));
    setText("optLogOutput", formatOutput(data.optimization_log));
    setText("assemblyOutput", formatOutput(data.assembly));

  } catch (error) {
    setText("tokensOutput", "Error: Unable to compile code.");
    setText("parseOutput", "No output yet...");
    setText("parseTreeOutput", "No output yet...");
    setText("semanticOutput", "No output yet...");
    setText("tacOutput", "No output yet...");
    setText("optimizedTacOutput", "No output yet...");
    setText("optLogOutput", "No output yet...");
    setText("assemblyOutput", "No output yet...");
    console.error(error);
  }
}

function setText(id, value) {
  const el = document.getElementById(id);
  if (el) {
    el.textContent = value;
  }
}

function formatOutput(data) {
  if (!data) return "No output.";

  if (Array.isArray(data)) {
    if (data.length === 0) return "No output.";
    return data
      .map(item => typeof item === "object" ? JSON.stringify(item, null, 2) : item)
      .join("\n\n");
  }

  if (typeof data === "object") {
    return JSON.stringify(data, null, 2);
  }

  return data.toString();
}

function clearAll() {
  document.getElementById("codeInput").value = "";

  setText("tokensOutput", "No output yet...");
  setText("parseOutput", "No output yet...");
  setText("parseTreeOutput", "No output yet...");
  setText("semanticOutput", "No output yet...");
  setText("tacOutput", "No output yet...");
  setText("optimizedTacOutput", "No output yet...");
  setText("optLogOutput", "No output yet...");
  setText("assemblyOutput", "No output yet...");
}

function loadSample() {
  document.getElementById("codeInput").value = `x = 5
y = 2
z = 3
b = 4

a = (x + y + z) - (x * y) + z - x

if a > b:
    c = a + b
else:
    c = a - b`;
}

function setLoadingState() {
  setText("tokensOutput", "Generating tokens...");
  setText("parseOutput", "Parsing source code...");
  setText("parseTreeOutput", "Building parse tree...");
  setText("semanticOutput", "Running semantic analysis...");
  setText("tacOutput", "Generating TAC...");
  setText("optimizedTacOutput", "Applying optimizations...");
  setText("optLogOutput", "Collecting optimization logs...");
  setText("assemblyOutput", "Generating x86-like assembly...");
}