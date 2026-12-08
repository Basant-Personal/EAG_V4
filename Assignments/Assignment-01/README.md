# ResearchMate

ResearchMate is a Manifest V3 Chrome extension for collecting webpage references, selected passages, personal notes, and tags in one local research library. It can also create on-device summaries with Chrome's built-in Summarizer API.

## Problem statement

Research gathered while browsing can become scattered across tabs, copied text, and separate notes. ResearchMate provides a small, searchable place to save a page and the context that makes it useful, without sending research to an application server.

## Objectives

- Capture the active page's title and URL, and optionally its selected text.
- Keep a personal research library with notes and multiple tags.
- Search, edit, and delete saved items.
- Offer local page summaries in three lengths/styles, including for text larger than one model input quota.
- Keep saved records in Chrome's local extension storage.

## Key features

- **Page capture:** Reads the active tab's title and URL. It captures selected text when the popup opens.
- **Notes and tags:** Add a personal note and comma-separated tags to a saved page.
- **Research library:** Display saved pages and summaries, search titles, URLs, selected text, notes, summaries, and tags, and edit or delete items.
- **Editable summaries:** Edit a saved AI summary in the item's edit form, including adding a summary when the record has none. The edited text is saved in the existing `summary` field.
- **Local AI summarisation:** Choose Short, Key Points, or Detailed. These map to `tldr`/`short`, `key-points`/`medium`, and `key-points`/`long` respectively.
- **Long-page chunking:** Check the model's `inputQuota` with `measureInputUsage()` instead of estimating tokens from character count. The implementation leaves a 20% quota margin, splits at paragraph boundaries when possible, and falls back to sentence, word, and grapheme boundaries for oversized sections. It summarizes each section and recursively consolidates intermediate summaries if they do not fit together, up to eight consolidation stages.
- **Safe summary display:** Render a small Markdown subset using DOM text and elements, rather than interpreting generated summary text as HTML.
- **Local persistence:** Store saved records in `chrome.storage.local`. Summaries are searchable and remain attached to their page record.

## Technology stack

- HTML for the popup interface.
- CSS for layout and styling.
- JavaScript ES modules for popup behavior and storage helpers.
- Chrome Extension Manifest V3, including the `activeTab`, `scripting`, and `storage` permissions.
- Chrome Tabs and Scripting APIs to identify the active tab and read its rendered page text.
- Chrome Storage API for local persistence.
- Chrome's built-in Summarizer API for on-device text summarisation.

The project has no external JavaScript libraries, AI service calls, API keys, application backend, or paid API dependency.

## Architecture

The extension is intentionally small and runs from its popup; it does not include a background service worker or a separate content-script file.

1. `manifest.json` declares the popup and the browser permissions it uses.
2. `popup.html` contains the capture form, summary controls, search field, library list, and edit-only summary field.
3. `popup.css` styles the popup and its summary and library states.
4. `popup.js` coordinates the interface. It uses `chrome.tabs.query()` and `chrome.scripting.executeScript()` to read the active page, handles saving/search/edit/delete, and calls the Summarizer API when the user selects **Summarise Page**.
5. `storage.js` reads and writes the `researchItems` array through `chrome.storage.local`.

A saved record has an ID and page information, with optional research fields. Its shape is similar to:

```js
{
  id: "unique-id",
  title: "Page title",
  url: "https://example.com/article",
  selectedText: "A passage selected on the page",
  note: "My research note",
  tags: ["AI", "reading list"],
  summary: "A Markdown-formatted summary",
  savedAt: "2026-12-08T10:00:00.000Z",
  updatedAt: "2026-12-08T10:05:00.000Z"
}
```

`summary` may be absent on older records. The popup treats it as optional and preserves other record fields when an item is edited.

## How local summarisation works

When **Summarise Page** is clicked, ResearchMate extracts rendered text from the active page. It prefers the longest `article`, `main`, or `[role="main"]` region, and falls back to the page body's rendered text. It then asks `Summarizer.availability()` about the model and creates a Summarizer session using the selected style. If Chrome needs to download its model, the popup reports download progress.

Before sending content, the extension reads the session's `inputQuota` and measures text with `measureInputUsage()`. Long content is split and each chunk is measured before `summarize()` is called. The same style is used for section summaries and later consolidation. The session is destroyed after the request completes.

The Summarizer is built into compatible versions of Chrome and runs the model on the user's device. ResearchMate does not send page text to a paid API or external AI provider. Chrome may need an initial model download; availability depends on the Chrome version, device, and profile. See Google's [Summarizer API documentation](https://developer.chrome.com/docs/ai/summarizer-api) and [guide to summarising within small context windows](https://developer.chrome.com/docs/ai/scale-summarization).

## Installation and setup

1. Use a desktop version of Chrome that supports the built-in Summarizer API. Chrome documents the API as available starting with Chrome 138; device and profile requirements can affect availability.
2. Open `chrome://extensions`.
3. Turn on **Developer mode**.
4. Select **Load unpacked**.
5. Select the `Assignments/Assignment-01/` folder in this repository.
6. Pin the ResearchMate toolbar icon if it is not visible.

No package installation or build step is required.

## How to use ResearchMate

1. Open a webpage. To capture a selection, select text before opening the extension.
2. Click the ResearchMate toolbar icon. The popup fills in the page title, URL, and available selection.
3. Add a note and comma-separated tags, then choose **Save research**.
4. To summarise the page, choose a style and select **Summarise Page**. Wait for any model download and summarisation progress to finish.
5. Select **Save summary with this page** to attach the result to its saved record. If the page is not saved yet, this action creates a record for it.
6. Search the library using text from a title, URL, selection, note, summary, or tag.
7. Select **Edit** on a saved item to update its page fields, note, tags, or AI summary. Select **Delete** to remove the item.

## Validation status

The extension was manually tested in Chrome. Functional testing covered webpage capture, selected text, notes, tags, AI summarisation, all three summary styles, long-page chunking, saving and editing summaries, searching, and deleting saved items.

Static checks were also performed on the manifest JSON, popup HTML, and source formatting.

Testing was performed on a compatible Chrome installation. Summarizer availability may vary depending on the browser version and device configuration.

## Current limitations

- Page access is limited to the active tab and pages where Chrome allows script injection. Browser-internal pages and some restricted documents cannot be read.
- Page extraction uses a simple `article`/`main`/`body` heuristic. Pages with unusual layouts, dynamically loaded text, or content inside frames may not be captured completely.
- Summarizer availability depends on Chrome and device support. The first use may download the model, and summarisation requires the model to be available.
- Long-page splitting uses punctuation and whitespace heuristics. It retains the source text across chunks, but a split may not preserve every sentence's context; AI summaries can also omit details.
- Consolidation is limited to eight stages. If the model cannot reduce the intermediate summaries enough, the popup reports a failure rather than sending an over-quota input.
- Summary editing is plain text with Markdown display support; the edit field does not provide a live Markdown preview.
- `chrome.storage.local` is scoped to the current Chrome profile. ResearchMate does not currently sync or export saved items.

## Possible future enhancements

- Add import/export for saved research and optional backup workflows.
- Improve page extraction for reader views and content inside frames.
- Add summary preview and richer Markdown editing.
- Add automated tests for chunk boundaries, quota checks, saved-record preservation, and error paths.
- Provide configurable chunk safety margins and consolidation settings.

## Project structure

```text
Assignments/Assignment-01/
├── README.md       # Project overview and usage guide
├── manifest.json   # Manifest V3 metadata, popup, and permissions
├── popup.html      # Research capture, summary, and library interface
├── popup.css       # Popup styles
├── popup.js        # Page capture, summarisation, and library interactions
└── storage.js      # chrome.storage.local helpers
```
