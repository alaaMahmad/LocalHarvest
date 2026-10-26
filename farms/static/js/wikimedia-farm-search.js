document.addEventListener("DOMContentLoaded", () => {
  const root = document.querySelector("[data-wikimedia-farm]");
  if (!root) return;

  const farmNameInput = document.getElementById("id_name");
  const searchButton = root.querySelector("[data-wikimedia-search]");
  const resultsBox = root.querySelector("[data-wikimedia-results]");
  const selectedInput = root.querySelector("[data-wikimedia-selected]");
  const authorInput = root.querySelector("[data-wikimedia-author]");
  const licenseInput = root.querySelector("[data-wikimedia-license]");
  const sourceInput = root.querySelector("[data-wikimedia-source]");
  const selectionNote = root.querySelector("[data-wikimedia-selection]");
  const uploadInput = document.querySelector('input[name="image"]');

  function setStatus(message, className = "") {
    resultsBox.replaceChildren();
    const note = document.createElement("p");
    note.className = `wikimedia-farm-status ${className}`.trim();
    note.textContent = message;
    resultsBox.appendChild(note);
  }

  function clearSelection() {
    selectedInput.value = "";
    authorInput.value = "";
    licenseInput.value = "";
    sourceInput.value = "";
    selectionNote.hidden = true;
    selectionNote.textContent = "";
    root.querySelectorAll(".wikimedia-farm-card").forEach((card) => {
      card.classList.remove("is-selected");
    });
  }

  async function searchPhotos() {
    const query = farmNameInput ? farmNameInput.value.trim() : "";
    if (query.length < 2) {
      setStatus("أدخل اسم المزرعة في خانة اسم المزرعة أعلاه أولًا.");
      if (farmNameInput) farmNameInput.focus();
      return;
    }

    searchButton.disabled = true;
    setStatus("جارٍ البحث عن صور مناسبة...");
    try {
      const url = new URL(root.dataset.url, window.location.origin);
      url.searchParams.set("q", query);
      const response = await fetch(url, {
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "تعذّر البحث عن الصور.");

      resultsBox.replaceChildren();
      if (!data.results || data.results.length === 0) {
        setStatus(`لم نعثر على صور للمزرعة "${query}". جرّب اسمًا آخر أو ارفع صورة من جهازك.`);
        return;
      }

      const status = document.createElement("p");
      status.className = "wikimedia-farm-status";
      status.textContent = `نتائج البحث عن "${data.query}". اختر الصورة المناسبة:`;
      resultsBox.appendChild(status);

      data.results.slice(0, 4).forEach((photo) => {
        const card = document.createElement("button");
        card.type = "button";
        card.className = "wikimedia-farm-card";
        card.setAttribute("aria-label", `اختيار صورة: ${photo.title || "صورة مزرعة"}`);

        const image = document.createElement("img");
        image.src = photo.thumbnail_url || photo.image_url;
        image.alt = photo.title || "صورة مزرعة";
        image.loading = "lazy";

        const caption = document.createElement("span");
        caption.textContent = photo.title || "صورة من ويكيميديا كومنز";
        const credit = document.createElement("span");
        credit.textContent = `المصدر: ${photo.author || "غير محدد"} · ${photo.license || "تحقق من الترخيص"}`;
        card.append(image, caption, credit);

        card.addEventListener("click", () => {
          clearSelection();
          selectedInput.value = photo.image_url || "";
          authorInput.value = photo.author || "Wikimedia Commons";
          licenseInput.value = photo.license || "";
          sourceInput.value = photo.source_url || photo.license_url || photo.image_url || "";
          card.classList.add("is-selected");
          selectionNote.textContent = "تم اختيار الصورة. سيتم حفظها عند الضغط على «حفظ المزرعة».";
          selectionNote.hidden = false;
          if (uploadInput) uploadInput.value = "";
        });
        resultsBox.appendChild(card);
      });
    } catch (error) {
      setStatus(error.message || "حدث خطأ أثناء البحث. حاول مرة أخرى.", "is-error");
    } finally {
      searchButton.disabled = false;
    }
  }

  searchButton.addEventListener("click", searchPhotos);
  if (uploadInput) {
    uploadInput.addEventListener("change", () => {
      if (uploadInput.files && uploadInput.files.length) {
        clearSelection();
        selectionNote.textContent = "سيتم استخدام الصورة التي رفعتها من جهازك.";
        selectionNote.hidden = false;
      }
    });
  }
});
