// Keep Chrome Storage API calls in one place so the popup code stays focused
// on handling the interface.
const STORAGE_KEY = "researchItems";

export async function getResearchItems() {
  const result = await chrome.storage.local.get(STORAGE_KEY);
  // Older or unexpected data should not prevent the popup from opening.
  return Array.isArray(result[STORAGE_KEY]) ? result[STORAGE_KEY] : [];
}

export async function saveResearchItems(items) {
  await chrome.storage.local.set({ [STORAGE_KEY]: items });
}
