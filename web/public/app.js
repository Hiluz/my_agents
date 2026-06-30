const screens = {
  input: document.getElementById("input-screen"),
  loading: document.getElementById("loading-screen"),
  results: document.getElementById("results-screen"),
  error: document.getElementById("error-screen"),
};

function show(name) {
  Object.values(screens).forEach((s) => s.classList.add("hidden"));
  screens[name].classList.remove("hidden");
}

const form = document.getElementById("topic-form");
const input = document.getElementById("topic-input");

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const topic = input.value.trim();
  if (!topic) return;

  document.getElementById("loading-topic").textContent = topic;
  show("loading");

  try {
    const res = await fetch("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ topic }),
    });
    if (!res.ok) throw new Error("השרת דחה את הבקשה");
    const { jobId } = await res.json();
    pollStatus(jobId, topic);
  } catch (err) {
    showError(err.message);
  }
});

function pollStatus(jobId, topic) {
  const timer = setInterval(async () => {
    try {
      const res = await fetch(`/api/status/${jobId}`);
      const { status, error } = await res.json();
      if (status === "running") return;
      clearInterval(timer);
      if (status === "error") {
        showError(error || "שגיאה לא ידועה");
      } else {
        const result = await (await fetch(`/api/result/${jobId}`)).json();
        renderResults(result, topic);
      }
    } catch (err) {
      clearInterval(timer);
      showError(err.message);
    }
  }, 3000);
}

function renderResults(result, topic) {
  document.getElementById("results-topic").textContent = topic;
  const container = document.getElementById("cards");
  container.innerHTML = "";

  for (const agent of result.agents) {
    container.appendChild(agentCard(agent));
  }
  if (result.final && result.final.html) {
    container.appendChild(finalCard(result.final.html));
  }
  show("results");
}

function agentCard(agent) {
  const card = el("div", "card");
  card.dataset.agent = agent.id;
  card.appendChild(cardHead(agent.icon, agent.name));

  if (agent.type === "images") {
    const gallery = el("div", "card-images");
    if (agent.images.length === 0) {
      gallery.appendChild(el("p", "card-body", "לא הופקו תמונות"));
    } else {
      for (const src of agent.images) {
        const img = document.createElement("img");
        img.src = src;
        img.alt = agent.name;
        gallery.appendChild(img);
      }
    }
    card.appendChild(gallery);
  } else {
    card.appendChild(el("div", "card-body", agent.content));
  }
  return card;
}

function finalCard(html) {
  const card = el("div", "card");
  card.dataset.agent = "final";
  card.appendChild(cardHead("📄", "המאמר הסופי"));
  const frame = document.createElement("iframe");
  frame.className = "final-frame";
  frame.srcdoc = html;
  card.appendChild(frame);
  return card;
}

function cardHead(icon, name) {
  const head = el("div", "card-head");
  head.appendChild(el("span", "icon", icon));
  head.appendChild(el("span", "name", name));
  return head;
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function showError(message) {
  document.getElementById("error-message").textContent = message;
  show("error");
}

document.getElementById("restart").addEventListener("click", reset);
document.getElementById("error-restart").addEventListener("click", reset);
function reset() {
  input.value = "";
  show("input");
}
