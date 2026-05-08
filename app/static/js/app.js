const state = {
  token: localStorage.getItem("if_access_token"),
  refreshToken: localStorage.getItem("if_refresh_token"),
  user: JSON.parse(localStorage.getItem("if_user") || "null"),
};

document.addEventListener("DOMContentLoaded", () => {
  renderNav();
  bindNavSearch();
  const page = document.body.dataset.page;
  if (page === "home") initHome();
  if (page === "login") bindLogin();
  if (page === "register") bindRegister();
  if (page === "create-question") initCreateQuestion();
  if (page === "question-detail") initQuestionDetail();
  if (page === "create-sub") bindCreateSub();
  if (page === "sub-detail") initSubDetail();
  if (page === "search") initSearch();
  if (page === "profile") initProfile();
  if (page === "admin") initAdmin();
});

async function api(path, options = {}, _retry = true) {
  const headers = options.headers || {};
  if (!(options.body instanceof FormData)) headers["Content-Type"] = "application/json";
  if (state.token) headers.Authorization = `Bearer ${state.token}`;
  const response = await fetch(path, { ...options, headers });
  const payload = await response.json().catch(() => ({}));
  if (response.status === 401 && _retry && state.refreshToken) {
    const refreshed = await tryRefreshToken();
    if (refreshed) return api(path, options, false);
    logout();
    return;
  }
  if (!response.ok || payload.ok === false) {
    throw new Error(payload.error || "Request failed");
  }
  return payload.data;
}

async function tryRefreshToken() {
  try {
    const response = await fetch("/api/auth/refresh", {
      method: "POST",
      headers: { Authorization: `Bearer ${state.refreshToken}` },
    });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok || !payload.data?.access_token) return false;
    state.token = payload.data.access_token;
    localStorage.setItem("if_access_token", state.token);
    return true;
  } catch {
    return false;
  }
}

function renderNav() {
  const nav = document.getElementById("nav-auth");
  if (!nav) return;
  if (state.user) {
    nav.innerHTML = `
      <a href="/users/${state.user._id}" class="hidden text-sm font-semibold text-zinc-700 sm:inline">${escapeHtml(state.user.username)}</a>
      ${state.user.role === "admin" || state.user.role === "moderator" ? '<a href="/admin" class="rounded border border-zinc-300 px-3 py-2 text-sm font-medium hover:bg-zinc-50">Mod</a>' : ""}
      <button id="logout-button" class="rounded bg-zinc-900 px-3 py-2 text-sm font-semibold text-white hover:bg-zinc-800">Logout</button>
    `;
    document.getElementById("logout-button").addEventListener("click", logout);
  } else {
    nav.innerHTML = `
      <a href="/login" class="rounded border border-zinc-300 px-3 py-2 text-sm font-medium hover:bg-zinc-50">Login</a>
      <a href="/register" class="rounded bg-orange-600 px-3 py-2 text-sm font-semibold text-white hover:bg-orange-700">Register</a>
    `;
  }
}

function bindNavSearch() {
  const form = document.getElementById("nav-search-form");
  if (!form) return;
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const query = document.getElementById("nav-search").value.trim();
    if (query) window.location.href = `/search?q=${encodeURIComponent(query)}`;
  });
}

async function logout() {
  try {
    await api("/api/auth/logout", { method: "POST" });
  } catch (_) {
    // The frontend still clears local state when a token has already expired.
  }
  localStorage.removeItem("if_access_token");
  localStorage.removeItem("if_refresh_token");
  localStorage.removeItem("if_user");
  window.location.href = "/";
}

function bindLogin() {
  document.getElementById("login-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = formData(event.target);
    try {
      const result = await api("/api/auth/login", { method: "POST", body: JSON.stringify(data) });
      saveSession(result);
      window.location.href = "/";
    } catch (error) {
      toast(error.message, true);
    }
  });
}

function bindRegister() {
  document.getElementById("register-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = formData(event.target);
    if (data.password !== data.confirm_password) return toast("Passwords do not match", true);
    data.interests = splitTags(data.interests);
    try {
      const result = await api("/api/auth/register", { method: "POST", body: JSON.stringify(data) });
      saveSession(result);
      window.location.href = "/";
    } catch (error) {
      toast(error.message, true);
    }
  });
}

function saveSession(result) {
  state.token = result.access_token;
  state.refreshToken = result.refresh_token;
  state.user = result.user;
  localStorage.setItem("if_access_token", state.token);
  localStorage.setItem("if_refresh_token", state.refreshToken);
  localStorage.setItem("if_user", JSON.stringify(state.user));
}

async function initHome() {
  if (!state.token) return;
  document.getElementById("landing").classList.add("hidden");
  document.getElementById("home-app").classList.remove("hidden");
  const sort = document.getElementById("feed-sort");
  sort.addEventListener("change", loadFeed);
  await Promise.all([loadFeed(), loadTrendingTopics(), loadRecommendedSubs()]);
}

async function loadFeed() {
  const sort = document.getElementById("feed-sort").value;
  const feed = await api(`/api/questions/feed?sort=${encodeURIComponent(sort)}`);
  document.getElementById("feed-list").innerHTML = feed.map(postCard).join("") || emptyState("No posts yet.");
}

async function loadTrendingTopics() {
  const topics = await api("/api/ai/trending-topics");
  document.getElementById("trending-topics").innerHTML = topics.map((item) => `
    <div class="flex items-center justify-between rounded bg-zinc-50 px-3 py-2">
      <span>${escapeHtml(item.topic)}</span><strong>${item.score}</strong>
    </div>
  `).join("") || emptyState("No trends yet.");
}

async function loadRecommendedSubs() {
  const subs = await api("/api/subs/recommended");
  document.getElementById("recommended-subs").innerHTML = subs.map((sub) => `
    <a href="/subs/${sub.slug}" class="rounded border border-zinc-200 px-3 py-2 hover:bg-zinc-50">
      <strong>${escapeHtml(sub.name)}</strong>
      <span class="block text-xs text-zinc-500">${escapeHtml(sub.ai_topic_label || sub.category || "")}</span>
    </a>
  `).join("") || emptyState("Join a few subs to improve recommendations.");
}

async function initCreateQuestion() {
  requireAuth();
  const subs = await api("/api/subs");
  document.getElementById("question-sub").innerHTML = subs.map((sub) => `<option value="${sub._id}">${escapeHtml(sub.name)}</option>`).join("");
  document.getElementById("question-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = formData(event.target);
    data.tags = splitTags(data.tags);
    try {
      const analysis = await api("/api/ai/analyze-question", { method: "POST", body: JSON.stringify(data) });
      renderQuestionPreview(analysis);
      const created = await api("/api/questions", { method: "POST", body: JSON.stringify(data) });
      renderQuestionPreview({ ...analysis, created });
      toast("Question posted");
    } catch (error) {
      toast(error.message, true);
    }
  });
}

function renderQuestionPreview(analysis) {
  const target = document.getElementById("question-ai-preview");
  target.classList.remove("hidden");
  const duplicates = analysis.duplicate_candidates || analysis.created?.duplicate_candidates || [];
  target.innerHTML = `
    <h2 class="font-semibold">AI Analysis</h2>
    <p class="mt-2"><strong>Topic:</strong> ${escapeHtml(analysis.ai_topic)}</p>
    <p><strong>Difficulty:</strong> ${escapeHtml(analysis.ai_difficulty_level)}</p>
    <p><strong>Summary:</strong> ${escapeHtml(analysis.ai_summary || "")}</p>
    <div class="mt-2 flex flex-wrap gap-2">${(analysis.ai_generated_tags || []).map(tag).join("")}</div>
    ${duplicates.length ? `<div class="mt-3 rounded border border-amber-300 bg-amber-50 p-3"><strong>Possible duplicates:</strong>${duplicates.map((item) => `<a class="block text-amber-800 underline" href="/questions/${item.question_id}">${escapeHtml(item.title)} (${item.similarity})</a>`).join("")}</div>` : ""}
    ${analysis.created ? `<a class="mt-3 inline-flex rounded bg-zinc-900 px-3 py-2 text-white" href="/questions/${analysis.created._id}">Open question</a>` : ""}
  `;
}

async function initQuestionDetail() {
  const questionId = document.body.dataset.questionId;
  await Promise.all([loadQuestion(questionId), loadComments(questionId), loadSimilar(questionId)]);
  document.getElementById("comment-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    requireAuth();
    const data = formData(event.target);
    try {
      await api(`/api/questions/${questionId}/comments`, { method: "POST", body: JSON.stringify(data) });
      event.target.reset();
      await loadComments(questionId);
      await loadQuestion(questionId);
    } catch (error) {
      toast(error.message, true);
    }
  });
}

async function loadQuestion(questionId) {
  const question = await api(`/api/questions/${questionId}`);
  document.getElementById("question-detail").innerHTML = `
    <div class="flex gap-4">
      <div class="grid h-fit gap-2 text-center">
        <button class="vote-button" onclick="voteQuestion('${question._id}','upvote')">^</button>
        <strong>${question.upvotes - question.downvotes}</strong>
        <button class="vote-button" onclick="voteQuestion('${question._id}','downvote')">v</button>
      </div>
      <article class="min-w-0 flex-1">
        <div class="text-sm text-zinc-500">
          <a href="/subs/${question.sub?.slug || ""}" class="font-semibold text-zinc-700">${escapeHtml(question.sub?.name || "Sub")}</a>
          by ${escapeHtml(question.author?.username || "unknown")}
        </div>
        <h1 class="mt-2 text-2xl font-bold">${escapeHtml(question.title)}</h1>
        <p class="mt-3 whitespace-pre-wrap text-zinc-800">${escapeHtml(question.body)}</p>
        <div class="mt-4 flex flex-wrap gap-2">${[...(question.tags || []), ...(question.ai_generated_tags || [])].slice(0, 10).map(tag).join("")}</div>
        <div class="mt-4 grid gap-2 rounded bg-zinc-50 p-3 text-sm text-zinc-700">
          <p><strong>AI topic:</strong> ${escapeHtml(question.ai_topic)} | <strong>Difficulty:</strong> ${escapeHtml(question.ai_difficulty_level)}</p>
          <p><strong>Summary:</strong> ${escapeHtml(question.ai_summary || "No summary")}</p>
          <p><strong>Rating:</strong> ${question.rating_score || 0}/5 (${question.total_ratings || 0}) | <strong>Views:</strong> ${question.views_count || 0} | <strong>Answers:</strong> ${question.comments_count || 0}</p>
        </div>
        <div class="mt-4 flex flex-wrap gap-2">
          ${ratingButtons("rateQuestion", question._id)}
        </div>
      </article>
    </div>
  `;
}

async function loadSimilar(questionId) {
  const similar = await api(`/api/questions/${questionId}/similar`);
  document.getElementById("similar-questions").innerHTML = similar.map((item) => `
    <a href="/questions/${item._id}" class="rounded border border-zinc-200 px-3 py-2 hover:bg-zinc-50">
      ${escapeHtml(item.title)}
      <span class="block text-xs text-zinc-500">Similarity ${item.similarity || ""}</span>
    </a>
  `).join("") || emptyState("No similar posts yet.");
}

async function loadComments(questionId) {
  const comments = await api(`/api/questions/${questionId}/comments`);
  document.getElementById("comments-list").innerHTML = comments.map(commentCard).join("") || emptyState("No answers yet.");
}

function commentCard(comment) {
  const status = comment.status !== "active" ? `<span class="rounded bg-amber-100 px-2 py-1 text-xs text-amber-800">${escapeHtml(comment.status)}</span>` : "";
  return `
    <article class="rounded border border-zinc-200 bg-white p-4">
      <div class="flex flex-wrap items-center gap-2 text-sm text-zinc-500">
        <strong class="text-zinc-700">${escapeHtml(comment.author?.username || "unknown")}</strong>
        ${comment.is_best_answer ? '<span class="rounded bg-emerald-100 px-2 py-1 text-xs font-semibold text-emerald-800">Best answer</span>' : ""}
        ${status}
        <span>Quality ${comment.ai_quality_score}/100</span>
        <span>Toxicity ${comment.ai_toxicity_score}</span>
      </div>
      <p class="mt-2 whitespace-pre-wrap">${escapeHtml(comment.body)}</p>
      <div class="mt-3 flex flex-wrap items-center gap-2 text-sm">
        <button class="rounded border border-zinc-300 px-2 py-1" onclick="voteComment('${comment._id}','upvote')">Upvote ${comment.upvotes}</button>
        <button class="rounded border border-zinc-300 px-2 py-1" onclick="voteComment('${comment._id}','downvote')">Downvote ${comment.downvotes}</button>
        <button class="rounded border border-zinc-300 px-2 py-1" onclick="replyToComment('${comment._id}')">Reply</button>
        <button class="rounded border border-zinc-300 px-2 py-1" onclick="bestAnswer('${comment._id}')">Best</button>
        ${ratingButtons("rateComment", comment._id)}
      </div>
      ${comment.replies?.length ? `<div class="comment-children mt-4 grid gap-3">${comment.replies.map(commentCard).join("")}</div>` : ""}
    </article>
  `;
}

async function bindCreateSub() {
  requireAuth();
  document.getElementById("sub-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = formData(event.target);
    data.tags = splitTags(data.tags);
    try {
      const sub = await api("/api/subs", { method: "POST", body: JSON.stringify(data) });
      window.location.href = `/subs/${sub.slug}`;
    } catch (error) {
      toast(error.message, true);
    }
  });
}

async function initSubDetail() {
  const slug = document.body.dataset.subSlug;
  const sub = await api(`/api/subs/${slug}`);
  document.getElementById("sub-detail").innerHTML = `
    <div class="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
      <div>
        <p class="text-sm font-semibold uppercase tracking-wide text-orange-700">${escapeHtml(sub.ai_topic_label || sub.category || "")}</p>
        <h1 class="mt-1 text-3xl font-bold">${escapeHtml(sub.name)}</h1>
        <p class="mt-2 max-w-3xl text-zinc-700">${escapeHtml(sub.description)}</p>
        <div class="mt-3 flex flex-wrap gap-2">${(sub.tags || []).map(tag).join("")}</div>
        <p class="mt-3 text-sm text-zinc-500">${sub.members?.length || 0} members | Rating ${sub.rating_score || 0}/5</p>
      </div>
      <div class="flex flex-wrap gap-2">
        <button onclick="joinSub('${sub._id}')" class="rounded bg-orange-600 px-4 py-2 font-semibold text-white">Join</button>
        ${ratingButtons("rateSub", sub._id)}
      </div>
    </div>
  `;
  document.getElementById("sub-posts").innerHTML = (sub.posts || []).map(postCard).join("") || emptyState("No posts in this sub yet.");
}

function initSearch() {
  const params = new URLSearchParams(window.location.search);
  const form = document.getElementById("search-form");
  if (params.get("q")) {
    form.q.value = params.get("q");
    runSearch();
  }
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    runSearch();
  });
}

async function runSearch() {
  const form = document.getElementById("search-form");
  const query = form.q.value.trim();
  const mode = form.mode.value;
  if (!query) return;
  const data = mode === "semantic"
    ? await api(`/api/search/semantic?q=${encodeURIComponent(query)}`)
    : await api(`/api/search?q=${encodeURIComponent(query)}`);
  const questions = data.questions || [];
  const subs = data.subs || [];
  const users = data.users || [];
  document.getElementById("search-results").innerHTML = `
    <div><h2 class="mb-3 text-xl font-bold">Questions</h2><div class="grid gap-3">${questions.map(postCard).join("") || emptyState("No matching questions.")}</div></div>
    ${mode === "keyword" ? `<div class="grid gap-5 lg:grid-cols-2">
      <section><h2 class="mb-3 text-xl font-bold">Subs</h2><div class="grid gap-2">${subs.map((sub) => `<a href="/subs/${sub.slug}" class="rounded border border-zinc-200 bg-white p-3">${escapeHtml(sub.name)}</a>`).join("") || emptyState("No subs.")}</div></section>
      <section><h2 class="mb-3 text-xl font-bold">Users</h2><div class="grid gap-2">${users.map((user) => `<a href="/users/${user._id}" class="rounded border border-zinc-200 bg-white p-3">${escapeHtml(user.username)}</a>`).join("") || emptyState("No users.")}</div></section>
    </div>` : ""}
  `;
}

async function initProfile() {
  const userId = document.body.dataset.userId;
  const user = await api(`/api/users/${userId}`);
  document.getElementById("profile-card").innerHTML = `
    <h1 class="text-2xl font-bold">${escapeHtml(user.username)}</h1>
    <p class="mt-1 text-zinc-600">${escapeHtml(user.bio || "No bio yet.")}</p>
    <p class="mt-3 text-sm text-zinc-500">Role ${escapeHtml(user.role)} | Reputation ${user.reputation_score || 0} | Joined ${user.activity_stats?.subs_joined || 0} subs</p>
  `;
  if (state.token) {
    const interests = await api(`/api/users/${userId}/interests`);
    document.getElementById("interest-chart").innerHTML = Object.entries(interests.interest_vector || {}).map(([name, value]) => `
      <div>
        <div class="mb-1 flex justify-between text-sm"><span>${escapeHtml(name)}</span><strong>${Math.round(value * 100)}%</strong></div>
        <div class="h-2 rounded bg-zinc-100"><div class="h-2 rounded bg-orange-600" style="width:${Math.min(value * 100, 100)}%"></div></div>
      </div>
    `).join("") || emptyState("No interests yet.");
    const activity = await api(`/api/users/${userId}/activity`);
    document.getElementById("profile-activity").innerHTML = activity.map((item) => `<div class="rounded bg-zinc-50 px-3 py-2">${escapeHtml(item.event_type)} ${escapeHtml(item.target_type || "")}</div>`).join("") || emptyState("No activity.");
  }
}

async function initAdmin() {
  requireAuth();
  try {
    const data = await api("/api/admin/flagged");
    document.getElementById("admin-results").innerHTML = `
      <section><h2 class="mb-3 text-xl font-bold">Questions</h2><div class="grid gap-3">${data.questions.map(adminQuestion).join("") || emptyState("No flagged questions.")}</div></section>
      <section><h2 class="mb-3 text-xl font-bold">Comments</h2><div class="grid gap-3">${data.comments.map(adminComment).join("") || emptyState("No flagged comments.")}</div></section>
    `;
  } catch (error) {
    toast(error.message, true);
  }
}

function adminQuestion(question) {
  return `
    <article class="rounded border border-zinc-200 bg-white p-4">
      <a href="/questions/${question._id}" class="font-semibold">${escapeHtml(question.title)}</a>
      <p class="mt-1 text-sm text-zinc-600">Status ${escapeHtml(question.status)} | Duplicate ${question.is_duplicate_possible ? "yes" : "no"}</p>
      <div class="mt-3 flex gap-2">${adminButtons("question", question._id)}</div>
    </article>
  `;
}

function adminComment(comment) {
  return `
    <article class="rounded border border-zinc-200 bg-white p-4">
      <p>${escapeHtml(comment.body)}</p>
      <p class="mt-1 text-sm text-zinc-600">Status ${escapeHtml(comment.status)} | Quality ${comment.ai_quality_score} | Toxicity ${comment.ai_toxicity_score}</p>
      <div class="mt-3 flex gap-2">${adminButtons("comment", comment._id)}</div>
    </article>
  `;
}

function adminButtons(type, id) {
  return `
    <button class="rounded border border-zinc-300 px-2 py-1 text-sm" onclick="moderate('${type}','${id}','hide')">Hide</button>
    <button class="rounded border border-zinc-300 px-2 py-1 text-sm" onclick="moderate('${type}','${id}','restore')">Restore</button>
    <button class="rounded border border-red-300 px-2 py-1 text-sm text-red-700" onclick="moderate('${type}','${id}','delete')">Delete</button>
  `;
}

function postCard(post) {
  return `
    <article class="post-card rounded border border-zinc-200 bg-white p-4">
      <div class="flex gap-4">
        <div class="hidden w-12 shrink-0 text-center text-sm text-zinc-500 sm:block">
          <strong class="block text-lg text-zinc-900">${(post.upvotes || 0) - (post.downvotes || 0)}</strong>
          votes
        </div>
        <div class="min-w-0 flex-1">
          <div class="text-sm text-zinc-500">
            <a href="/subs/${post.sub?.slug || ""}" class="font-semibold text-zinc-700">${escapeHtml(post.sub?.name || "")}</a>
            <span>by ${escapeHtml(post.author?.username || "unknown")}</span>
          </div>
          <a href="/questions/${post._id}" class="mt-1 block text-lg font-bold hover:text-orange-700">${escapeHtml(post.title)}</a>
          <p class="mt-2 line-clamp text-sm text-zinc-700">${escapeHtml(post.ai_summary || post.body || "")}</p>
          <div class="mt-3 flex flex-wrap items-center gap-2 text-xs text-zinc-500">
            <span>${escapeHtml(post.ai_topic || "General")}</span>
            <span>${escapeHtml(post.ai_difficulty_level || "")}</span>
            <span>${post.comments_count || 0} answers</span>
            <span>${post.rating_score || 0}/5</span>
            ${post.feed_score ? `<span>feed ${post.feed_score}</span>` : ""}
          </div>
        </div>
      </div>
    </article>
  `;
}

async function voteQuestion(id, type) {
  requireAuth();
  await api(`/api/questions/${id}/vote`, { method: "POST", body: JSON.stringify({ vote_type: type }) });
  await loadQuestion(id);
}

async function voteComment(id, type) {
  requireAuth();
  await api(`/api/comments/${id}/vote`, { method: "POST", body: JSON.stringify({ vote_type: type }) });
  await loadComments(document.body.dataset.questionId);
}

async function rateQuestion(id, rating) {
  requireAuth();
  await api(`/api/questions/${id}/rate`, { method: "POST", body: JSON.stringify({ rating_value: rating }) });
  await loadQuestion(id);
}

async function rateComment(id, rating) {
  requireAuth();
  await api(`/api/comments/${id}/rate`, { method: "POST", body: JSON.stringify({ rating_value: rating }) });
  await loadComments(document.body.dataset.questionId);
}

async function rateSub(id, rating) {
  requireAuth();
  await api(`/api/subs/${id}/rate`, { method: "POST", body: JSON.stringify({ rating_value: rating }) });
  toast("Sub rated");
}

async function joinSub(id) {
  requireAuth();
  await api(`/api/subs/${id}/join`, { method: "POST" });
  toast("Joined sub");
}

async function replyToComment(id) {
  requireAuth();
  const body = window.prompt("Reply");
  if (!body) return;
  await api(`/api/comments/${id}/reply`, { method: "POST", body: JSON.stringify({ body }) });
  await loadComments(document.body.dataset.questionId);
}

async function bestAnswer(id) {
  requireAuth();
  try {
    await api(`/api/comments/${id}/best-answer`, { method: "POST" });
    await loadComments(document.body.dataset.questionId);
  } catch (error) {
    toast(error.message, true);
  }
}

async function moderate(type, id, action) {
  const method = action === "delete" ? "DELETE" : "POST";
  const suffix = action === "delete" ? "" : `/${action}`;
  await api(`/api/admin/content/${type}/${id}${suffix}`, { method });
  await initAdmin();
}

function ratingButtons(handler, id) {
  return `<span class="inline-flex overflow-hidden rounded border border-zinc-300">${[1, 2, 3, 4, 5].map((value) => `<button class="px-2 py-1 text-sm hover:bg-zinc-50" onclick="${handler}('${id}',${value})">${value}</button>`).join("")}</span>`;
}

function formData(form) {
  return Object.fromEntries(new FormData(form).entries());
}

function splitTags(value) {
  return String(value || "").split(",").map((item) => item.trim()).filter(Boolean);
}

function tag(value) {
  return `<span class="tag">${escapeHtml(value)}</span>`;
}

function emptyState(text) {
  return `<div class="rounded border border-dashed border-zinc-300 bg-white p-4 text-sm text-zinc-500">${escapeHtml(text)}</div>`;
}

function requireAuth() {
  if (!state.token) {
    window.location.href = "/login";
    throw new Error("Login required");
  }
}

function toast(message, isError = false) {
  const target = document.getElementById("toast");
  target.textContent = message;
  target.classList.toggle("border-red-300", isError);
  target.classList.toggle("text-red-700", isError);
  target.classList.remove("hidden");
  setTimeout(() => target.classList.add("hidden"), 3200);
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}
