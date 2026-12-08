import { getResearchItems, saveResearchItems } from "./storage.js";

const form = document.querySelector("#research-form");
const titleInput = document.querySelector("#page-title");
const urlInput = document.querySelector("#page-url");
const selectedTextInput = document.querySelector("#selected-text");
const noteInput = document.querySelector("#personal-note");
const editSummaryField = document.querySelector("#edit-summary-field");
const editSummaryInput = document.querySelector("#edit-summary");
const tagsInput = document.querySelector("#item-tags");
const saveButton = document.querySelector("#save-button");
const cancelEditButton = document.querySelector("#cancel-edit");
const searchInput = document.querySelector("#search-input");
const list = document.querySelector("#research-list");
const count = document.querySelector("#item-count");
const statusMessage = document.querySelector("#status-message");
const summarizeButton = document.querySelector("#summarize-button");
const summaryStyle = document.querySelector("#summary-style");
const summaryStatus = document.querySelector("#summary-status");
const downloadProgress = document.querySelector("#download-progress");
const summaryResult = document.querySelector("#summary-result");
const summaryContent = document.querySelector("#summary-content");
const saveSummaryButton = document.querySelector("#save-summary");

let researchItems = [];
let editingId = null;
let generatedSummary = "";
let summaryPage = null;

const SUMMARY_STYLES = {
  short: { type: "tldr", length: "short" },
  "key-points": { type: "key-points", length: "medium" },
  detailed: { type: "key-points", length: "long" }
};

// Leave some model input capacity unused so small differences in tokenization
// or surrounding context do not push a chunk over Chrome's quota.
const INPUT_QUOTA_SAFETY_FACTOR = 0.8;
const MAX_CONSOLIDATION_STAGES = 8;

function setStatus(message, kind = "") {
  statusMessage.textContent = message;
  statusMessage.dataset.kind = kind;
}

function setSummaryStatus(message, kind = "") {
  summaryStatus.textContent = message;
  summaryStatus.dataset.kind = kind;
}

function getErrorDetails(error) {
  const name = error?.name || "Error";
  const message = error?.message || String(error) || "No additional details were provided.";
  const details = `${name}: ${message}`;
  // Keep the browser's original page-access exception visible when we add
  // our own friendly error code around a rejected scripting call.
  return error?.cause ? `${details} (caused by ${getErrorDetails(error.cause)})` : details;
}

// Extract rendered, readable text (not HTML) from the active page. Prefer an
// article/main region when present so navigation and footer text are omitted.
async function extractActivePage() {
  const [tab] = await chrome.tabs.query({ active: true, lastFocusedWindow: true });
  if (!tab || tab.id === undefined) throw new Error("no-active-tab");

  let results;
  try {
    results = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => {
        const regions = Array.from(document.querySelectorAll("article, main, [role='main']"));
        const candidates = regions.map((region) => region.innerText || "").filter((text) => text.trim());
        const bodyText = document.body?.innerText || "";
        // The longest main/article region is a useful simple approximation of
        // the readable page content without requiring an external parser.
        const text = candidates.sort((a, b) => b.length - a.length)[0] || bodyText;
        return {
          title: document.title || "Untitled page",
          url: location.href,
          selectedText: window.getSelection()?.toString() || "",
          text: text.trim()
        };
      }
    });
  } catch (error) {
    // Chrome rejects script injection on browser-internal and other restricted pages.
    const pageError = new Error("page-content-unavailable");
    pageError.cause = error;
    throw pageError;
  }

  if (!results?.[0]?.result) throw new Error("page-content-unavailable");
  return results[0].result;
}

function formatMarkdownInline(text, parent) {
  // Support a small safe Markdown subset. All content is inserted as text
  // nodes; generated HTML is never interpreted as markup.
  const pattern = /(\[[^\]]+\]\(https?:\/\/[^\s)]+\)|\*\*[^*]+\*\*|__[^_]+__|`[^`]+`|\*[^*]+\*|_[^_]+_)/g;
  let lastIndex = 0;
  for (const match of text.matchAll(pattern)) {
    const token = match[0];
    const index = match.index;
    if (index > lastIndex) parent.append(document.createTextNode(text.slice(lastIndex, index)));

    if (token.startsWith("[")) {
      const linkMatch = token.match(/^\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)$/);
      if (linkMatch) {
        const link = document.createElement("a");
        link.textContent = linkMatch[1];
        link.href = linkMatch[2];
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        parent.append(link);
      } else {
        parent.append(document.createTextNode(token));
      }
    } else {
      const wrapper = document.createElement(token.startsWith("`") ? "code" :
        (token.startsWith("**") || token.startsWith("__")) ? "strong" : "em");
      const trimBy = token.startsWith("**") || token.startsWith("__") ? 2 : 1;
      wrapper.textContent = token.slice(trimBy, -trimBy);
      parent.append(wrapper);
    }
    lastIndex = index + token.length;
  }
  if (lastIndex < text.length) parent.append(document.createTextNode(text.slice(lastIndex)));
}

function renderMarkdown(markdown, parent) {
  parent.replaceChildren();
  let activeList = null;
  let activeListType = "";
  const closeList = () => { activeList = null; activeListType = ""; };

  for (const rawLine of markdown.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line) {
      closeList();
      continue;
    }

    const heading = line.match(/^#{1,3}\s+(.+)$/);
    if (heading) {
      closeList();
      const element = document.createElement("h3");
      formatMarkdownInline(heading[1], element);
      parent.append(element);
      continue;
    }

    const bullet = line.match(/^[-*+]\s+(.+)$/);
    const numbered = line.match(/^\d+[.)]\s+(.+)$/);
    if (bullet || numbered) {
      const listType = bullet ? "ul" : "ol";
      if (!activeList || activeListType !== listType) {
        closeList();
        activeList = document.createElement(listType);
        activeListType = listType;
        parent.append(activeList);
      }
      const item = document.createElement("li");
      formatMarkdownInline((bullet || numbered)[1], item);
      activeList.append(item);
      continue;
    }

    closeList();
    const paragraph = document.createElement("p");
    formatMarkdownInline(line.replace(/^>\s?/, ""), paragraph);
    parent.append(paragraph);
  }
}

function splitIntoParagraphs(text) {
  const paragraphs = [];
  const paragraphBreak = /\n[ \t]*\n+/g;
  let start = 0;

  // Attach each paragraph separator to the paragraph before it. This keeps
  // every original character, including whitespace, in the resulting chunks.
  for (const match of text.matchAll(paragraphBreak)) {
    const end = match.index + match[0].length;
    paragraphs.push(text.slice(start, end));
    start = end;
  }
  if (start < text.length) paragraphs.push(text.slice(start));
  return paragraphs;
}

function splitAtSentenceBoundaries(text) {
  const pieces = [];
  const sentenceEnd = /[.!?。！？]["'”’)]*(?:\s+|$)/gu;
  let start = 0;

  for (const match of text.matchAll(sentenceEnd)) {
    const end = match.index + match[0].length;
    pieces.push(text.slice(start, end));
    start = end;
  }
  if (start < text.length) pieces.push(text.slice(start));
  return pieces.length > 1 ? pieces : [];
}

function splitAtWordBoundaries(text) {
  const pieces = [];
  const wordAndSpace = /\s*\S+\s*/gu;
  let start = 0;

  for (const match of text.matchAll(wordAndSpace)) {
    if (match.index > start) pieces.push(text.slice(start, match.index));
    pieces.push(match[0]);
    start = match.index + match[0].length;
  }
  if (start < text.length) pieces.push(text.slice(start));
  return pieces.length > 1 ? pieces : [];
}

function getSmallerTextPieces(text) {
  // Prefer sentence boundaries, then word boundaries. Unbroken text is handled
  // separately so each fallback piece can be measured efficiently.
  const sentences = splitAtSentenceBoundaries(text);
  if (sentences.length) return sentences;

  const words = splitAtWordBoundaries(text);
  if (words.length) return words;

  return [];
}

async function getInputQuota(summarizer) {
  const quota = summarizer.inputQuota;
  if (quota === Infinity) return { quota, safeQuota: quota };
  if (!Number.isFinite(quota) || quota <= 0) {
    throw new Error(`Chrome returned an invalid inputQuota value: ${quota}`);
  }
  return { quota, safeQuota: Math.floor(quota * INPUT_QUOTA_SAFETY_FACTOR) };
}

async function measureText(summarizer, text) {
  // This measures model input units (for example, tokens); character count
  // is deliberately not used as a substitute for the browser's quota API.
  return summarizer.measureInputUsage(text);
}

async function splitTextToFitQuota(summarizer, text, safeQuota) {
  const chunks = [];
  let currentChunk = "";

  async function addUnbrokenText(piece) {
    // A single very long word/URL has no sentence or word boundary to use.
    // Grow measured pieces, shrinking each attempt if it does not fit. The
    // size here is only a starting point; measureInputUsage decides whether it fits.
    const units = typeof Intl.Segmenter === "function"
      ? Array.from(new Intl.Segmenter(undefined, { granularity: "grapheme" }).segment(piece), (part) => part.segment)
      : Array.from(piece);
    let offset = 0;

    while (offset < units.length) {
      let amount = Math.min(256, units.length - offset);
      let fittedPiece = "";

      while (amount >= 1) {
        const candidate = units.slice(offset, offset + amount).join("");
        if (await measureText(summarizer, candidate) <= safeQuota) {
          fittedPiece = candidate;
          break;
        }
        amount = Math.floor(amount / 2);
      }

      if (!fittedPiece) {
        const error = new Error("A single character exceeds the safe input quota.");
        error.name = "QuotaExceededError";
        throw error;
      }

      chunks.push(fittedPiece);
      offset += amount;
    }
  }

  async function addPiece(piece) {
    if (!piece) return;

    const candidate = currentChunk + piece;
    if (await measureText(summarizer, candidate) <= safeQuota) {
      currentChunk = candidate;
      return;
    }

    // The current chunk is full; keep this piece for the next chunk.
    if (currentChunk) {
      chunks.push(currentChunk);
      currentChunk = "";
    }

    if (await measureText(summarizer, piece) <= safeQuota) {
      currentChunk = piece;
      return;
    }

    const smallerPieces = getSmallerTextPieces(piece);
    if (smallerPieces.length > 1) {
      for (const smallerPiece of smallerPieces) await addPiece(smallerPiece);
      return;
    }

    await addUnbrokenText(piece);
  }

  for (const paragraph of splitIntoParagraphs(text)) await addPiece(paragraph);
  if (currentChunk) chunks.push(currentChunk);

  // Measure completed chunks once more before returning them. This guards
  // every later summarize() call against the actual instance quota.
  for (const chunk of chunks) {
    const usage = await measureText(summarizer, chunk);
    if (usage > safeQuota) {
      const error = new Error(`A chunk uses ${usage} units; the safe limit is ${safeQuota}.`);
      error.name = "QuotaExceededError";
      throw error;
    }
  }
  return chunks;
}

async function summarizeMeasuredChunk(summarizer, text, safeQuota, stageLabel) {
  try {
    const usage = await measureText(summarizer, text);
    if (usage > safeQuota) {
      const error = new Error(`Input usage ${usage} exceeds the safe limit ${safeQuota}.`);
      error.name = "QuotaExceededError";
      throw error;
    }
    return await summarizer.summarize(text);
  } catch (error) {
    const stageError = new Error(`${stageLabel} failed.`);
    stageError.cause = error;
    throw stageError;
  }
}

async function runInStage(stageLabel, operation) {
  try {
    return await operation();
  } catch (error) {
    const stageError = new Error(`${stageLabel} failed.`);
    stageError.cause = error;
    throw stageError;
  }
}

async function summarizePageText(summarizer, text, safeQuota) {
  setSummaryStatus("Measuring the page against Chrome’s input quota…");
  const fullTextUsage = await runInStage(
    "Measuring the article input",
    () => measureText(summarizer, text)
  );
  if (fullTextUsage <= safeQuota) {
    setSummaryStatus("Summarising the full page…");
    return summarizeMeasuredChunk(summarizer, text, safeQuota, "Full-page summary");
  }

  setSummaryStatus("Preparing paragraph-based sections that fit Chrome’s quota…");
  const pageChunks = await runInStage(
    "Preparing article sections",
    () => splitTextToFitQuota(summarizer, text, safeQuota)
  );
  if (pageChunks.length === 0) throw new Error("The page did not contain usable text chunks.");

  let summaries = [];
  for (let index = 0; index < pageChunks.length; index += 1) {
    const section = index + 1;
    setSummaryStatus(`Summarising section ${section} of ${pageChunks.length}…`);
    summaries.push(await summarizeMeasuredChunk(
      summarizer,
      pageChunks[index],
      safeQuota,
      `Article section ${section} of ${pageChunks.length}`
    ));
  }

  // If the intermediate summaries still exceed the budget, summarize groups
  // of them in further stages until one final input fits.
  for (let stage = 1; stage <= MAX_CONSOLIDATION_STAGES; stage += 1) {
    const combinedSummaries = summaries.join("\n\n");
    const combinedUsage = await runInStage(
      `Measuring consolidation stage ${stage}`,
      () => measureText(summarizer, combinedSummaries)
    );
    if (combinedUsage <= safeQuota) {
      setSummaryStatus("Creating the final consolidated summary…");
      return summarizeMeasuredChunk(summarizer, combinedSummaries, safeQuota, "Final consolidation");
    }

    const groups = await runInStage(
      `Preparing consolidation stage ${stage}`,
      () => splitTextToFitQuota(summarizer, combinedSummaries, safeQuota)
    );
    if (groups.length < 2) {
      throw new Error("The intermediate summaries could not be divided into quota-safe groups.");
    }

    const nextSummaries = [];
    for (let index = 0; index < groups.length; index += 1) {
      const section = index + 1;
      setSummaryStatus(`Consolidating stage ${stage}, section ${section} of ${groups.length}…`);
      nextSummaries.push(await summarizeMeasuredChunk(
        summarizer,
        groups[index],
        safeQuota,
        `Consolidation stage ${stage}, section ${section} of ${groups.length}`
      ));
    }

    summaries = nextSummaries;
  }

  throw new Error(`Consolidation still exceeds the safe quota after ${MAX_CONSOLIDATION_STAGES} stages.`);
}

// Read the open page from the active tab. activeTab allows this after the
// user opens the extension, while scripting reads the current selection.
async function fillFromActiveTab() {
  try {
    const [tab] = await chrome.tabs.query({ active: true, lastFocusedWindow: true });
    if (!tab) {
      setStatus("Open a webpage to capture it.", "error");
      return;
    }

    titleInput.value = tab.title || "";
    urlInput.value = tab.url || "";

    if (tab.id !== undefined) {
      const results = await chrome.scripting.executeScript({
        target: { tabId: tab.id },
        // This function runs in the webpage, so it must not use popup variables.
        func: () => window.getSelection()?.toString() || ""
      });
      selectedTextInput.value = results[0]?.result || "";
    }

    setStatus("Page details are ready. Add a note or tags if you like.");
  } catch (error) {
    // Some browser pages, such as chrome:// pages, do not allow script access.
    setStatus("Page details may be unavailable on this browser page.", "error");
    console.warn("ResearchMate could not read the active page:", error);
  }
}

function makeTagList(value) {
  // Split comma-separated input, trim spaces, and remove duplicate tags.
  const tags = value.split(",").map((tag) => tag.trim()).filter(Boolean);
  return [...new Map(tags.map((tag) => [tag.toLowerCase(), tag])).values()];
}

function createElement(tagName, className, text = "") {
  const element = document.createElement(tagName);
  if (className) element.className = className;
  element.textContent = text;
  return element;
}

function makeEmptyState(message, detail) {
  const empty = createElement("div", "empty-state");
  empty.append(createElement("span", "empty-icon", "✳"));
  empty.append(createElement("strong", "", message));
  empty.append(createElement("p", "", detail));
  return empty;
}

function renderResearchItems() {
  const query = searchInput.value.trim().toLowerCase();
  const filteredItems = researchItems.filter((item) => {
    const searchableText = [item.title, item.url, item.selectedText, item.note, item.summary, ...(item.tags || [])]
      .join(" ")
      .toLowerCase();
    return searchableText.includes(query);
  });

  count.textContent = String(researchItems.length);
  list.replaceChildren();

  if (researchItems.length === 0) {
    list.append(makeEmptyState("Your library is ready", "Save this page to start collecting useful research."));
    return;
  }
  if (filteredItems.length === 0) {
    list.append(makeEmptyState("No matching research", "Try another title, note, URL, or tag."));
    return;
  }

  // Newest items appear first. Build cards with textContent so saved text is
  // displayed safely, even when it contains HTML-looking characters.
  filteredItems.sort((a, b) => (b.savedAt || "").localeCompare(a.savedAt || ""));
  for (const item of filteredItems) list.append(makeResearchCard(item));
}

function makeResearchCard(item) {
  const card = createElement("article", "research-card");
  const top = createElement("div", "card-top");
  const heading = createElement("div", "");
  const link = createElement("a", "card-title", item.title || "Untitled page");
  link.href = item.url || "#";
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  heading.append(link);

  let host = item.url;
  try { host = new URL(item.url).hostname; } catch { /* Keep the original URL if it is unusual. */ }
  heading.append(createElement("p", "card-host", host || "No URL"));
  top.append(heading);
  card.append(top);

  if (item.selectedText) card.append(createElement("p", "card-text quote", `“${item.selectedText}”`));
  if (item.summary) {
    const savedSummary = createElement("div", "markdown-content card-summary");
    renderMarkdown(item.summary, savedSummary);
    card.append(savedSummary);
  }
  if (item.note) card.append(createElement("p", "card-text card-note", item.note));

  if (item.tags?.length) {
    const tags = createElement("div", "tag-list");
    for (const tag of item.tags) tags.append(createElement("span", "tag", tag));
    card.append(tags);
  }

  const bottom = createElement("div", "card-bottom");
  const date = item.savedAt ? new Date(item.savedAt).toLocaleDateString() : "Saved research";
  bottom.append(createElement("span", "saved-date", date));
  const actions = createElement("div", "card-actions");
  const editButton = createElement("button", "text-button", "Edit");
  editButton.type = "button";
  editButton.addEventListener("click", () => beginEdit(item));
  const deleteButton = createElement("button", "text-button delete", "Delete");
  deleteButton.type = "button";
  deleteButton.addEventListener("click", () => deleteItem(item.id));
  actions.append(editButton, deleteButton);
  bottom.append(actions);
  card.append(bottom);
  return card;
}

function beginEdit(item) {
  editingId = item.id;
  titleInput.value = item.title || "";
  urlInput.value = item.url || "";
  selectedTextInput.value = item.selectedText || "";
  noteInput.value = item.note || "";
  editSummaryInput.value = item.summary || "";
  editSummaryField.hidden = false;
  tagsInput.value = (item.tags || []).join(", ");
  saveButton.innerHTML = "Update research";
  cancelEditButton.hidden = false;
  setStatus("Editing saved research.");
  titleInput.focus();
}

async function summarizeActivePage() {
  if (typeof Summarizer === "undefined") {
    setSummaryStatus("This Chrome version does not provide the built-in Summarizer API. Update Chrome and try again.", "error");
    return;
  }

  summarizeButton.disabled = true;
  summaryResult.hidden = true;
  downloadProgress.hidden = true;
  downloadProgress.value = 0;
  generatedSummary = "";
  summaryPage = null;
  saveSummaryButton.textContent = "Save summary with this page";
  setSummaryStatus("Checking the local summarizer and reading this page…");

  let summarizer;
  try {
    // Start both operations during the button click. Creating a summarizer
    // below remains part of this user-initiated action, which Chrome requires
    // when it needs to download its on-device model.
    const availabilityPromise = Summarizer.availability();
    const pagePromise = extractActivePage();
    const [availability, page] = await Promise.all([availabilityPromise, pagePromise]);

    if (availability === "unavailable") {
      setSummaryStatus("Chrome reports that the on-device summarizer is unavailable on this device or profile.", "error");
      return;
    }
    if (!["available", "downloadable", "downloading"].includes(availability)) {
      setSummaryStatus(`Chrome returned an unknown summarizer state: ${availability}.`, "error");
      return;
    }

    const pageText = (page.text || "").trim();
    if (!pageText) {
      setSummaryStatus("No readable text was found on this page. Try a regular article or document page.", "error");
      return;
    }

    summaryPage = page;

    if (availability === "downloadable") {
      setSummaryStatus("Chrome needs to download its on-device model. Download starts from this button click.");
    } else if (availability === "downloading") {
      setSummaryStatus("Chrome is downloading its on-device model.");
    } else {
      setSummaryStatus("The local model is ready. Creating your summary…");
    }

    // Downloading the model requires a fresh user gesture. If Chrome's
    // asynchronous checks took too long, ask for another click before create().
    if ((availability === "downloadable" || availability === "downloading") &&
        navigator.userActivation && !navigator.userActivation.isActive) {
      setSummaryStatus("Click Summarise Page again to start the model download.", "error");
      return;
    }

    const style = SUMMARY_STYLES[summaryStyle.value] || SUMMARY_STYLES["key-points"];
    summarizer = await Summarizer.create({
      ...style,
      format: "markdown",
      monitor(monitor) {
        // Chrome sends a number from 0 to 1 as the model download advances.
        monitor.addEventListener("downloadprogress", (event) => {
          downloadProgress.hidden = false;
          downloadProgress.value = Math.max(0, Math.min(1, event.loaded));
          const percent = Math.round(downloadProgress.value * 100);
          setSummaryStatus(`Downloading Chrome’s on-device model: ${percent}%`);
        });
      }
    });

    const { safeQuota } = await runInStage(
      "Reading Chrome's Summarizer input quota",
      () => getInputQuota(summarizer)
    );
    generatedSummary = await summarizePageText(summarizer, pageText, safeQuota);
    if (!generatedSummary.trim()) throw new Error("empty-summary");

    renderMarkdown(generatedSummary, summaryContent);
    summaryResult.hidden = false;
    downloadProgress.hidden = true;
    saveSummaryButton.textContent = "Save summary with this page";
    setSummaryStatus("Summary created locally. Review it, then save it with this page if you want.", "success");
  } catch (error) {
    console.error("ResearchMate summarization error:", error);
    downloadProgress.hidden = true;
    const errorDetails = getErrorDetails(error);
    if (error?.name === "QuotaExceededError") {
      setSummaryStatus(`This page is still too long for the local model. Try a shorter page or selected passage. (${errorDetails})`, "error");
    } else if (error?.name === "NotAllowedError") {
      setSummaryStatus(`Chrome needs a fresh user click to start the model. Click Summarise Page again. (${errorDetails})`, "error");
    } else if (error?.message === "no-active-tab" || error?.message === "page-content-unavailable") {
      setSummaryStatus(`Chrome could not access the active page. Open a normal webpage and try again. (${errorDetails})`, "error");
    } else if (error?.message === "empty-summary") {
      setSummaryStatus(`Chrome did not return a summary. Try another style or page. (${errorDetails})`, "error");
    } else if (error?.name === "NotReadableError" || error?.name === "AbortError") {
      setSummaryStatus(`Chrome could not start or finish the local model. Check its AI settings and try again. (${errorDetails})`, "error");
    } else {
      setSummaryStatus(`Summarisation failed. ${errorDetails}`, "error");
    }
  } finally {
    // Free the local model session after each summary to release resources.
    summarizer?.destroy?.();
    summarizeButton.disabled = false;
  }
}

async function saveSummaryWithPage() {
  if (!generatedSummary || !summaryPage) return;

  const now = new Date().toISOString();
  const matchingIndex = researchItems.findIndex((item) => item.url === summaryPage.url);
  let item;

  if (matchingIndex >= 0) {
    // Change only the summary and updated time so existing notes, tags,
    // selected text, and IDs are left intact.
    item = { ...researchItems[matchingIndex], summary: generatedSummary, updatedAt: now };
    researchItems = researchItems.map((savedItem, index) => index === matchingIndex ? item : savedItem);
  } else {
    // If the user already typed notes and tags for this same page, include
    // those draft values when the summary creates the first saved record.
    const sameDraftPage = urlInput.value.trim() === summaryPage.url;
    item = {
      id: crypto.randomUUID(),
      title: sameDraftPage && titleInput.value.trim() ? titleInput.value.trim() : summaryPage.title,
      url: summaryPage.url,
      selectedText: sameDraftPage && selectedTextInput.value.trim() ? selectedTextInput.value.trim() : summaryPage.selectedText,
      note: sameDraftPage ? noteInput.value.trim() : "",
      tags: sameDraftPage ? makeTagList(tagsInput.value) : [],
      summary: generatedSummary,
      savedAt: now,
      updatedAt: now
    };
    researchItems = [item, ...researchItems];
  }

  try {
    await saveResearchItems(researchItems);
    renderResearchItems();
    saveSummaryButton.textContent = "Summary saved with this page";
    setSummaryStatus("The summary is saved with this page in your local research library.", "success");
  } catch (error) {
    console.error("ResearchMate storage error:", error);
    setSummaryStatus("The summary was created, but could not be saved. Please try again.", "error");
  }
}

function resetForm() {
  editingId = null;
  form.reset();
  editSummaryField.hidden = true;
  saveButton.innerHTML = '<span aria-hidden="true">＋</span> Save research';
  cancelEditButton.hidden = true;
}

async function deleteItem(id) {
  researchItems = researchItems.filter((item) => item.id !== id);
  try {
    await saveResearchItems(researchItems);
    if (editingId === id) resetForm();
    renderResearchItems();
    setStatus("Research item deleted.", "success");
  } catch (error) {
    setStatus("Could not delete this item. Please try again.", "error");
    console.error("ResearchMate storage error:", error);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const now = new Date().toISOString();
  const existingItem = editingId ? researchItems.find((item) => item.id === editingId) : null;
  const item = {
    // Keep fields this form does not directly edit when updating an item.
    ...(existingItem || {}),
    id: existingItem?.id || crypto.randomUUID(),
    title: titleInput.value.trim(),
    url: urlInput.value.trim(),
    selectedText: selectedTextInput.value.trim(),
    note: noteInput.value.trim(),
    tags: makeTagList(tagsInput.value),
    // The edit-only field updates the stored summary directly. New items
    // still receive summaries through the separate Summarise Page flow.
    summary: existingItem ? editSummaryInput.value.trim() : (existingItem?.summary || ""),
    savedAt: existingItem?.savedAt || now,
    updatedAt: now
  };

  if (existingItem) {
    researchItems = researchItems.map((savedItem) => savedItem.id === editingId ? item : savedItem);
  } else {
    researchItems = [item, ...researchItems];
  }

  try {
    await saveResearchItems(researchItems);
    resetForm();
    await fillFromActiveTab();
    renderResearchItems();
    setStatus(existingItem ? "Your changes are saved." : "Research saved to your library.", "success");
  } catch (error) {
    setStatus("Could not save this item. Please try again.", "error");
    console.error("ResearchMate storage error:", error);
  }
});

cancelEditButton.addEventListener("click", async () => {
  resetForm();
  await fillFromActiveTab();
});

searchInput.addEventListener("input", renderResearchItems);
summarizeButton.addEventListener("click", summarizeActivePage);
saveSummaryButton.addEventListener("click", saveSummaryWithPage);

// The shortcut hint matches the platform keyboard: Ctrl+K on Windows/Linux,
// Command+K on macOS. It places the cursor in the search box.
document.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
    event.preventDefault();
    searchInput.focus();
  }
});

async function startPopup() {
  try {
    researchItems = await getResearchItems();
    renderResearchItems();
    await fillFromActiveTab();
  } catch (error) {
    setStatus("Could not load your local research.", "error");
    console.error("ResearchMate could not load:", error);
  }
}

startPopup();
