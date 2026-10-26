(() => {
  const button = document.getElementById("commons-search-button");
  if (!button) return;

  const form = button.closest("form");
  const nameInput = document.getElementById("id_name");
  const status = document.getElementById("commons-search-status");
  const resultsBox = document.getElementById("commons-results");
  const imageUrlInput = document.getElementById("selected-commons-image-url");
  const authorInput = document.getElementById("selected-commons-author");
  const licenseInput = document.getElementById("selected-commons-license");
  const licenseUrlInput = document.getElementById(
    "selected-commons-source-url",
  );
  const uploadInput = document.getElementById("id_image");

  // ترتيب البطاقات من اليمين إلى اليسار.
  resultsBox.dir = "rtl";

  function csrfToken() {
    const input = form.querySelector('input[name="csrfmiddlewaretoken"]');

    return input ? input.value : "";
  }

  function selectResult(item, card) {
    imageUrlInput.value = item.image_url;
    authorInput.value = item.copyright || item.author || "Wikimedia Commons";
    licenseInput.value = item.license || "";
    licenseUrlInput.value = item.source_url || item.license_url || item.image_url;

    resultsBox.querySelectorAll(".commons-result-card").forEach((element) => {
      element.classList.remove("is-selected");
    });

    card.classList.add("is-selected");

    status.textContent =
      "تم اختيار الصورة. ستُحفظ مع المحصول عند الضغط على حفظ المحصول.";

    if (uploadInput) {
      uploadInput.value = "";
    }
  }

  button.addEventListener("click", async () => {
    const name = nameInput ? nameInput.value.trim() : "";

    if (!name) {
      status.textContent = "أدخل اسم المحصول أولًا، ثم اضغط على زر البحث.";

      if (nameInput) nameInput.focus();
      return;
    }

    button.disabled = true;
    status.textContent = "جارٍ البحث عن صور مناسبة...";
    resultsBox.replaceChildren();

    try {
      const body = new URLSearchParams({ name });

      const response = await fetch(button.dataset.url, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
          "X-CSRFToken": csrfToken(),
        },
        body,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "تعذّر البحث عن الصور.");
      }

      if (!data.results || data.results.length === 0) {
        status.textContent =
          `لم نعثر على صور متاحة لـ "${name}". ` +
          "جرّب الاسم الإنجليزي أو ارفع صورة من جهازك.";

        return;
      }

      status.textContent = `نتائج البحث عن: ${data.query}. اختر الصورة المناسبة:`;

      // يعرض النتائج الأربع كحد أقصى، حسب ترتيب الخادم.
      data.results.slice(0, 4).forEach((item) => {
        const card = document.createElement("div");
        card.className = "commons-result-card";

        const img = document.createElement("img");
        img.src = item.thumbnail_url || item.image_url;
        img.alt = item.scientific_name || item.common_name || "صورة نبات";
        img.loading = "lazy";

        const title = document.createElement("p");
        title.textContent = item.title || item.common_name || "صورة محصول";

        const scientific = document.createElement("p");
        scientific.textContent =
          "صورة من ويكيميديا كومنز";

        const credit = document.createElement("p");
        credit.textContent =
          `المصدر: ${item.author || "غير محدد"} · ` +
          `${item.license || "تحقق من الترخيص"}`;

        const choose = document.createElement("button");
        choose.type = "button";
        choose.textContent = "اختيار هذه الصورة";

        choose.addEventListener("click", () => {
          selectResult(item, card);
        });

        card.append(img, title, scientific, credit, choose);
        resultsBox.append(card);
      });
    } catch (error) {
      status.textContent =
        error.message || "حدث خطأ أثناء البحث. حاول مرة أخرى.";
    } finally {
      button.disabled = false;
    }
  });

  if (uploadInput) {
    uploadInput.addEventListener("change", () => {
      if (uploadInput.files.length) {
        imageUrlInput.value = "";
        authorInput.value = "";
        licenseInput.value = "";
        licenseUrlInput.value = "";

        status.textContent = "سيتم استخدام الصورة التي رفعتها من جهازك.";
      }
    });
  }
})();
