const preview = document.getElementById("preview");
const dropZone = document.getElementById("dropZone");
const fileInput = document.getElementById("fileInput");
const photoList = document.getElementById("photoList");

// ── Preview ──

function refreshPreview(mode) {
  const ts = Date.now();
  if (mode === "photo") {
    preview.src = `/api/photo?t=${ts}`;
  } else {
    preview.src = `/api/dashboard?t=${ts}`;
  }
}

// ── Mode switch ──

async function loadConfig() {
  const resp = await fetch("/api/config");
  const config = await resp.json();
  const radio = document.querySelector(`input[name="mode"][value="${config.mode}"]`);
  if (radio) radio.checked = true;
}

document.querySelectorAll('input[name="mode"]').forEach((radio) => {
  radio.addEventListener("change", async (e) => {
    await fetch("/api/config", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode: e.target.value }),
    });
  });
});

// ── Photo upload ──

async function uploadFile(file) {
  const form = new FormData();
  form.append("file", file);
  const resp = await fetch("/api/photos", { method: "POST", body: form });
  if (resp.ok) {
    loadPhotos();
  }
}

dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropZone.classList.add("dragover");
});

dropZone.addEventListener("dragleave", () => {
  dropZone.classList.remove("dragover");
});

dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("dragover");
  for (const file of e.dataTransfer.files) {
    uploadFile(file);
  }
});

fileInput.addEventListener("change", () => {
  for (const file of fileInput.files) {
    uploadFile(file);
  }
  fileInput.value = "";
});

// ── Photo list ──

async function loadPhotos() {
  const resp = await fetch("/api/photos");
  const photos = await resp.json();

  photoList.innerHTML = "";
  for (const photo of photos) {
    const div = document.createElement("div");
    div.className = "photo-item";

    const img = document.createElement("img");
    img.src = `/api/preview/${encodeURIComponent(photo.filename)}`;
    img.alt = photo.filename;
    img.title = photo.filename;
    img.addEventListener("click", () => {
      preview.src = img.src;
    });

    const btn = document.createElement("button");
    btn.className = "delete-btn";
    btn.textContent = "×";
    btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      await fetch(`/api/photos/${encodeURIComponent(photo.filename)}`, {
        method: "DELETE",
      });
      loadPhotos();
    });

    div.appendChild(img);
    div.appendChild(btn);
    photoList.appendChild(div);
  }
}

// ── Init ──

loadConfig();
loadPhotos();
