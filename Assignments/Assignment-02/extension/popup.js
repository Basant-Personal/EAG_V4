const API_URL = "http://127.0.0.1:8000/generate/stream";

const promptForm = document.getElementById("prompt-form");
const promptInput = document.getElementById("prompt-input");
const providerSelect = document.getElementById("provider-select");
const generateButton = document.getElementById("generate-button");

const statusMessage = document.getElementById("status-message");
const streamOutput = document.getElementById("stream-output");
const structuredResult = document.getElementById("structured-result");


function updateStatus(message, kind = "info") {
  statusMessage.textContent = message;
  statusMessage.dataset.kind = kind;
}


function displayStructuredResult(result) {
  structuredResult.replaceChildren();

  const title = document.createElement("h3");
  title.textContent = result.title;
  structuredResult.appendChild(title);

  const summary = document.createElement("p");
  summary.textContent = result.summary;
  structuredResult.appendChild(summary);

  const pointsHeading = document.createElement("h3");
  pointsHeading.textContent = "Key Points";
  structuredResult.appendChild(pointsHeading);

  const pointsList = document.createElement("ul");

  result.key_points.forEach((point) => {
    const item = document.createElement("li");
    item.textContent = point;
    pointsList.appendChild(item);
  });

  structuredResult.appendChild(pointsList);

  const termsHeading = document.createElement("h3");
  termsHeading.textContent = "Technical Terms";
  structuredResult.appendChild(termsHeading);

  result.technical_terms.forEach((term) => {
    const item = document.createElement("p");
    item.textContent = `${term.term}: ${term.definition}`;
    structuredResult.appendChild(item);
  });

  const difficulty = document.createElement("p");
  difficulty.textContent = `Difficulty: ${result.difficulty}`;
  structuredResult.appendChild(difficulty);
}


function handleServerEvent(eventName, data) {
  switch (eventName) {
    case "status":
      updateStatus(data.message);
      break;

    case "chunk":
      streamOutput.textContent += data.text;
      streamOutput.scrollTop = streamOutput.scrollHeight;
      break;

    case "retry":
      streamOutput.textContent = "";
      updateStatus(data.message);
      break;

    case "validation_failed":
      streamOutput.textContent = "";
      updateStatus(
        "Response validation failed. Requesting a correction..."
      );
      break;

    case "complete":
      displayStructuredResult(data);
      updateStatus("Response generated and validated successfully.", "success");
      generateButton.disabled = false;
      break;

    case "error":
      updateStatus(data.message || "An unexpected error occurred.", "error");
      generateButton.disabled = false;
      break;

    default:
      console.log("Unknown event:", eventName, data);
  }
}


async function generateResponse(prompt) {
  streamOutput.textContent = "";
  structuredResult.replaceChildren();
  updateStatus("Connecting to AI backend...");

  generateButton.disabled = true;

  try {
    const response = await fetch(API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        prompt,
        provider: providerSelect.value
})
    });

    if (!response.ok) {
      throw new Error(`Backend returned HTTP ${response.status}`);
    }

    if (!response.body) {
      throw new Error("Streaming response is not available.");
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();

    let buffer = "";

    while (true) {
      const { value, done } = await reader.read();

      if (done) break;

      buffer += decoder.decode(value, { stream: true });

      const events = buffer.split("\n\n");
      buffer = events.pop();

      for (const eventText of events) {
        if (!eventText.trim()) continue;

        let eventName = "message";
        let dataText = "";

        for (const line of eventText.split("\n")) {
          if (line.startsWith("event:")) {
            eventName = line.slice(6).trim();
          } else if (line.startsWith("data:")) {
            dataText += line.slice(5).trim();
          }
        }

        if (dataText) {
          const data = JSON.parse(dataText);
          handleServerEvent(eventName, data);
        }
      }
    }

  } catch (error) {
    console.error("Generation error:", error);
    updateStatus(error.message, "error");
    generateButton.disabled = false;
  }
}


promptForm.addEventListener("submit", (event) => {
  event.preventDefault();

  const prompt = promptInput.value.trim();

  if (!prompt) {
    updateStatus("Please enter a prompt.", "error");
    return;
  }

  generateResponse(prompt);
});
