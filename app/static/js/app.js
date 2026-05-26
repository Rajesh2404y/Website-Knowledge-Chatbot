const state = {
  collection: localStorage.getItem("rag_collection") || "",
  theme: localStorage.getItem("rag_theme") || "dark",
  indexedSite: localStorage.getItem("rag_site_title") || "",
  indexedChunks: Number(localStorage.getItem("rag_chunk_count") || 0),
  recents: JSON.parse(localStorage.getItem("rag_recent_questions") || "[]"),
  progressTimer: null,
};

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => Array.from(document.querySelectorAll(selector));

function setText(element, value) {
  if (element) element.textContent = value;
}

function bind(element, eventName, handler) {
  if (element) element.addEventListener(eventName, handler);
}

const elements = {
  body: document.body,
  sidebar: $("#sidebar"),
  openSidebar: $("#openSidebar"),
  collapseSidebar: $("#collapseSidebar"),
  mobileOverlay: $("#mobileOverlay"),
  messages: $("#messages"),
  scrapeForms: $$(".js-scrape-form"),
  chatForm: $("#chatForm"),
  urlInputs: $$(".js-url-input"),
  questionInput: $("#questionInput"),
  scrapeStatuses: $$(".js-scrape-status"),
  siteTitles: $$(".js-site-title"),
  sourceMetas: $$(".js-source-meta"),
  chunkCounts: $$(".js-chunk-count"),
  collectionNames: $$(".js-collection-name"),
  newChatButton: $("#newChatButton"),
  scrapeButtons: $$(".js-scrape-button"),
  sendButton: $("#sendButton"),
  indexStatuses: $$(".js-index-status"),
  chatSourceLabel: $("#chatSourceLabel"),
  themeToggle: $("#themeToggle"),
  themeToggleButton: $("#themeToggleButton"),
  resetStateButton: $("#resetStateButton"),
  clearHistoryButton: $("#clearHistoryButton"),
  pageHeading: $("#pageHeading"),
  pageHelp: $("#pageHelp"),
  navLinks: $$(".nav-item[data-target]"),
  fileInput: $("#fileInput"),
  dropZone: $("#dropZone"),
  filePreview: $("#filePreview"),
  recentLists: $$(".js-recent-list"),
  historyMessages: $("#historyMessages"),
  dashboardStatus: $("#dashboardStatus"),
  dashboardSourceTitle: $("#dashboardSourceTitle"),
  dashboardSourceSummary: $("#dashboardSourceSummary"),
  kbMeta: $("#kbMeta"),
};

const viewLabels = {
  dashboardView: "Dashboard",
  chatView: "Chat",
  websitesView: "Websites",
  knowledgeView: "Knowledge Base",
  historyView: "History",
  settingsView: "Settings",
};

const viewHelps = {
  dashboardView: "Use the sidebar to move through your workspace.",
  chatView: "Ask a question after indexing a website.",
  websitesView: "Add one website source for this workspace.",
  knowledgeView: "Browse answers from the indexed content.",
  historyView: "Review your recent questions.",
  settingsView: "Change your theme or reset stored data.",
};

function initializeIcons() {
  if (window.lucide) window.lucide.createIcons();
}

function setTheme(theme) {
  state.theme = theme;
  localStorage.setItem("rag_theme", theme);
  document.documentElement.classList.toggle("dark", theme === "dark");
  $$(".theme-icon-moon").forEach((icon) => icon.classList.toggle("hidden", theme === "dark"));
  $$(".theme-icon-sun").forEach((icon) => icon.classList.toggle("hidden", theme !== "dark"));
}

function setAllText(items, value) {
  items.forEach((element) => setText(element, value));
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function renderMarkdown(content) {
  const safeContent = escapeHtml(content || "");
  if (!window.marked) return safeContent.replace(/\n/g, "<br />");
  marked.setOptions({ breaks: true, gfm: true, mangle: false, headerIds: false });
  return marked.parse(safeContent);
}

function normalizeScore(score) {
  const numeric = Number(score);
  if (!Number.isFinite(numeric)) return "Source";
  return numeric <= 1 ? `${Math.round(numeric * 100)}%` : numeric.toFixed(2);
}

function setStatus(message, tone = "muted") {
  elements.scrapeStatuses.forEach((status) => {
    status.className =
      tone === "good"
        ? "helper-text text-emerald-600 dark:text-emerald-400 js-scrape-status"
        : tone === "bad"
          ? "helper-text text-rose-600 dark:text-rose-400 js-scrape-status"
          : "helper-text js-scrape-status";
    setText(status, message);
  });
}

function updateSourceUi() {
  const hasSource = Boolean(state.collection);
  setAllText(elements.collectionNames, state.collection || "-");
  setAllText(elements.siteTitles, state.indexedSite || "No website added");
  setAllText(elements.sourceMetas, hasSource ? "Ready for questions." : "Waiting for content.");
  setAllText(elements.chunkCounts, String(state.indexedChunks || 0));
  setAllText(elements.indexStatuses, hasSource ? "Ready" : "Empty");
  elements.indexStatuses.forEach((status) => status.classList.toggle("ready", hasSource));
  setText(elements.chatSourceLabel, hasSource ? state.indexedSite : "No source selected");
  setText(elements.dashboardStatus, hasSource ? `Website indexed: ${state.indexedSite}.` : "Index a website to begin.");
  setText(elements.dashboardSourceTitle, state.indexedSite || "No site indexed yet.");
  setText(elements.dashboardSourceSummary, hasSource ? `You can ask questions about ${state.indexedSite}.` : "The knowledge base starts after you add a website.");
  setText(elements.kbMeta, hasSource ? `Answer questions from the ${state.indexedSite} knowledge base.` : "Use the Websites tab to index a site first.");
}

function showView(viewId) {
  $$(".view-panel").forEach((panel) => {
    panel.hidden = panel.id !== viewId;
  });
  elements.navLinks.forEach((link) => link.classList.toggle("active", link.dataset.target === viewId));
  setText(elements.pageHeading, viewLabels[viewId] || "NexaMind");
  setText(elements.pageHelp, viewHelps[viewId] || "");
  if (viewId === "historyView") loadHistory();
  closeMobileSidebar();
}

function updateProgress(active = -1, doneThrough = -1) {
  $$(".js-pipeline-steps").forEach((progress) => {
    Array.from(progress.querySelectorAll("span")).forEach((step, index) => {
      step.classList.toggle("active", index === active);
      step.classList.toggle("done", index <= doneThrough);
    });
  });
}

function startProgress() {
  let step = 0;
  updateProgress(0, -1);
  clearInterval(state.progressTimer);
  state.progressTimer = setInterval(() => {
    step = Math.min(step + 1, 3);
    updateProgress(step, step - 1);
  }, 900);
}

function finishProgress(success) {
  clearInterval(state.progressTimer);
  state.progressTimer = null;
  updateProgress(success ? 3 : -1, success ? 3 : -1);
}

function appendMessage(role, content, sources = []) {
  if (!elements.messages) return;
  const wrapper = document.createElement("article");
  wrapper.className = `message ${role === "user" ? "message-user" : "message-assistant"}`;

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  bubble.innerHTML = role === "assistant" ? renderMarkdown(content) : escapeHtml(content).replace(/\n/g, "<br />");
  wrapper.appendChild(bubble);

  if (sources.length) {
    const sourceList = document.createElement("div");
    sourceList.className = "source-list";
    sources.forEach((source, index) => {
      const link = document.createElement("a");
      link.className = "source-pill";
      link.href = source.url || "#";
      link.target = "_blank";
      link.rel = "noreferrer";
      link.innerHTML = `
        <span>Source ${escapeHtml(source.number || index + 1)}</span>
        <span class="source-score">${escapeHtml(normalizeScore(source.score))}</span>
      `;
      sourceList.appendChild(link);
    });
    wrapper.appendChild(sourceList);
  }

  elements.messages.appendChild(wrapper);
  elements.messages.scrollTop = elements.messages.scrollHeight;
}

function appendTyping() {
  if (!elements.messages) return;
  const wrapper = document.createElement("article");
  wrapper.id = "typing";
  wrapper.className = "message message-assistant";
  wrapper.innerHTML = `
    <div class="typing-card">
      <span class="typing-dot"></span>
      <span class="typing-dot"></span>
      <span class="typing-dot"></span>
    </div>
  `;
  elements.messages.appendChild(wrapper);
  elements.messages.scrollTop = elements.messages.scrollHeight;
}

function removeTyping() {
  $("#typing")?.remove();
}

function setButtonLoading(button, loading) {
  if (!button) return;
  button.disabled = loading;
  button.setAttribute("aria-busy", String(loading));
}

function setButtonsLoading(buttons, loading) {
  buttons.forEach((button) => setButtonLoading(button, loading));
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || data.message || "Request failed");
  return data;
}

async function handleScrape(event) {
  event.preventDefault();
  const urlInput = event.currentTarget.querySelector(".js-url-input");
  const url = urlInput?.value.trim();
  if (!url) return;
  elements.urlInputs.forEach((input) => {
    input.value = url;
  });

  setStatus("Reading website...");
  startProgress();
  setButtonsLoading(elements.scrapeButtons, true);

  try {
    const data = await requestJson("/scrape", {
      method: "POST",
      body: JSON.stringify({ url }),
    });

    state.collection = data.collection;
    state.indexedSite = data.title || url;
    state.indexedChunks = data.chunk_count || 0;
    localStorage.setItem("rag_collection", state.collection);
    localStorage.setItem("rag_site_title", state.indexedSite);
    localStorage.setItem("rag_chunk_count", String(state.indexedChunks));

    finishProgress(true);
    updateSourceUi();
    setStatus("Ready to chat.", "good");
    appendMessage("assistant", `Ready. Ask me about **${state.indexedSite}**.`);
    closeMobileSidebar();
  } catch (error) {
    finishProgress(false);
    setStatus(error.message, "bad");
    appendMessage("assistant", `I could not index that website: ${error.message}`);
  } finally {
    setButtonsLoading(elements.scrapeButtons, false);
  }
}

function saveRecent(question) {
  state.recents = [question, ...state.recents.filter((item) => item !== question)].slice(0, 5);
  localStorage.setItem("rag_recent_questions", JSON.stringify(state.recents));
  renderRecents();
}

function renderRecents() {
  elements.recentLists.forEach((recentList) => {
    if (!state.recents.length) {
      recentList.innerHTML = '<p class="empty-text">No conversations yet.</p>';
    } else {
      recentList.innerHTML = state.recents
        .map((item) => `<button class="recent-item" type="button" data-question="${escapeHtml(item)}">${escapeHtml(item)}</button>`)
        .join("");
    }
  });
}

function formatHistoryTime(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}

function renderHistoryMessages(messages) {
  if (!elements.historyMessages) return;
  if (!messages.length) {
    elements.historyMessages.innerHTML = '<p class="empty-text">No conversations yet.</p>';
    return;
  }

  elements.historyMessages.innerHTML = messages
    .map((message) => {
      const role = message.role === "assistant" ? "Assistant" : "You";
      const time = formatHistoryTime(message.timestamp);
      const content =
        message.role === "assistant"
          ? renderMarkdown(message.content || "")
          : escapeHtml(message.content || "").replace(/\n/g, "<br />");
      return `
        <article class="history-message">
          <div class="history-message-meta">
            <span>${role}</span>
            <time>${escapeHtml(time)}</time>
          </div>
          <div class="history-message-content">${content}</div>
        </article>
      `;
    })
    .join("");
}

async function loadHistory() {
  if (!elements.historyMessages) return;
  elements.historyMessages.innerHTML = '<p class="empty-text">Loading history...</p>';
  try {
    const data = await requestJson("/history");
    renderHistoryMessages(data.history || []);
  } catch (error) {
    elements.historyMessages.innerHTML = '<p class="empty-text">Could not load history.</p>';
  }
}

async function handleChat(event) {
  event.preventDefault();
  const question = elements.questionInput?.value.trim();
  if (!question) return;

  if (!state.collection) {
    appendMessage("assistant", "Add a website first, then I can answer from it.");
    return;
  }

  appendMessage("user", question);
  saveRecent(question);
  elements.questionInput.value = "";
  autoResizeComposer();
  appendTyping();
  setButtonLoading(elements.sendButton, true);

  try {
    const data = await requestJson("/chat", {
      method: "POST",
      body: JSON.stringify({ collection: state.collection, question }),
    });
    removeTyping();
    appendMessage("assistant", data.answer || "I could not find an answer in the website.", data.sources || []);
  } catch (error) {
    removeTyping();
    appendMessage("assistant", error.message);
  } finally {
    setButtonLoading(elements.sendButton, false);
  }
}

async function newChat() {
  await fetch("/history", { method: "DELETE" });
  if (elements.messages) elements.messages.innerHTML = "";
  appendMessage("assistant", state.collection ? "New chat started." : "Add a website to begin.");
}

async function clearHistory() {
  setButtonLoading(elements.clearHistoryButton, true);
  try {
    await fetch("/history", { method: "DELETE" });
    state.recents = [];
    localStorage.removeItem("rag_recent_questions");
    renderRecents();
    renderHistoryMessages([]);
    if (elements.messages) elements.messages.innerHTML = "";
    appendMessage("assistant", state.collection ? "History cleared." : "History cleared. Add a website to begin.");
  } catch (error) {
    appendMessage("assistant", "I could not clear history. Please try again.");
  } finally {
    setButtonLoading(elements.clearHistoryButton, false);
  }
}

function resetAppState() {
  localStorage.removeItem("rag_collection");
  localStorage.removeItem("rag_site_title");
  localStorage.removeItem("rag_chunk_count");
  localStorage.removeItem("rag_recent_questions");
  state.collection = "";
  state.indexedSite = "";
  state.indexedChunks = 0;
  state.recents = [];
  if (elements.messages) elements.messages.innerHTML = "";
  updateSourceUi();
  renderRecents();
  appendMessage("assistant", "App reset. Add a website to begin.");
}

function autoResizeComposer() {
  if (!elements.questionInput) return;
  elements.questionInput.style.height = "auto";
  elements.questionInput.style.height = `${Math.min(elements.questionInput.scrollHeight, 144)}px`;
}

function renderFilePreview(files) {
  if (!elements.filePreview) return;
  const pdfs = Array.from(files).filter((file) => file.name.toLowerCase().endsWith(".pdf"));
  if (!pdfs.length) return;

  elements.filePreview.innerHTML = pdfs
    .slice(0, 5)
    .map(
      (file) => `
        <div class="file-pill">
          <i data-lucide="file-text" class="h-4 w-4 shrink-0"></i>
          <span class="truncate">${escapeHtml(file.name)}</span>
        </div>
      `
    )
    .join("");
  initializeIcons();
}

function openMobileSidebar() {
  elements.sidebar?.classList.add("open");
  elements.mobileOverlay?.classList.add("open");
}

function closeMobileSidebar() {
  elements.sidebar?.classList.remove("open");
  elements.mobileOverlay?.classList.remove("open");
}

function bindEvents() {
  elements.scrapeForms.forEach((form) => bind(form, "submit", handleScrape));
  bind(elements.chatForm, "submit", handleChat);
  bind(elements.newChatButton, "click", newChat);
  bind(elements.themeToggle, "click", () => setTheme(state.theme === "dark" ? "light" : "dark"));
  bind(elements.themeToggleButton, "click", () => setTheme(state.theme === "dark" ? "light" : "dark"));
  bind(elements.resetStateButton, "click", resetAppState);
  bind(elements.clearHistoryButton, "click", clearHistory);
  elements.navLinks.forEach((link) => bind(link, "click", () => showView(link.dataset.target)));
  bind(elements.openSidebar, "click", openMobileSidebar);
  bind(elements.mobileOverlay, "click", closeMobileSidebar);
  bind(elements.collapseSidebar, "click", () => elements.body.classList.toggle("sidebar-collapsed"));

  bind(elements.questionInput, "input", autoResizeComposer);
  bind(elements.questionInput, "keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      elements.chatForm?.requestSubmit();
    }
  });

  bind(elements.fileInput, "change", (event) => renderFilePreview(event.target.files));
  ["dragenter", "dragover"].forEach((type) => {
    bind(elements.dropZone, type, (event) => {
      event.preventDefault();
      elements.dropZone?.classList.add("dragging");
    });
  });
  ["dragleave", "drop"].forEach((type) => {
    bind(elements.dropZone, type, (event) => {
      event.preventDefault();
      elements.dropZone?.classList.remove("dragging");
    });
  });
  bind(elements.dropZone, "drop", (event) => renderFilePreview(event.dataTransfer.files));

  elements.recentLists.forEach((recentList) => {
    bind(recentList, "click", (event) => {
      const item = event.target.closest("[data-question]");
      if (!item) return;
      if (!elements.questionInput) return;
      showView("chatView");
      elements.questionInput.value = item.dataset.question;
      autoResizeComposer();
      elements.questionInput.focus();
      closeMobileSidebar();
    });
  });
}

function boot() {
  setTheme(state.theme);
  initializeIcons();
  updateSourceUi();
  showView("dashboardView");
  updateProgress(-1, -1);
  renderRecents();
  bindEvents();
  appendMessage(
    "assistant",
    state.collection ? `Ready. Ask me about **${state.indexedSite || "the website"}**.` : "Add a website to begin."
  );
}

boot();
