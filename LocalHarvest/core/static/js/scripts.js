(() => {
  function initializeFarmAI() {
    const assistants = document.querySelectorAll("[data-ai-farm]");

    assistants.forEach((assistant) => {
      if (assistant.dataset.aiInitialized === "true") return;

      const form = assistant.closest("form");
      const button = assistant.querySelector("[data-ai-generate]");
      const status = assistant.querySelector("[data-ai-status]");
      const instructions = assistant.querySelector('[name="ai_instructions"]');

      if (!form || !button || !status || !instructions) {
        console.error("Farm AI: لم يتم العثور على أحد العناصر المطلوبة.", {
          form,
          button,
          status,
          instructions,
        });
        return;
      }

      assistant.dataset.aiInitialized = "true";

      const getField = (name) =>
        form.querySelector(`[name="${name}"]`)?.value?.trim() || "";

      button.addEventListener("click", async () => {
        const name = getField("name");

        if (!name) {
          status.textContent = "أدخل اسم المزرعة أولًا.";
          form.querySelector('[name="name"]')?.focus();
          return;
        }

        const descriptionField = form.querySelector('[name="description"]');

        if (!descriptionField) {
          status.textContent = "لم يتم العثور على حقل وصف المزرعة.";
          return;
        }

        const originalButtonText = button.textContent;
        button.disabled = true;
        status.textContent = "جارٍ إنشاء الوصف، يرجى الانتظار...";

        try {
          const csrfToken = form.querySelector(
            '[name="csrfmiddlewaretoken"]',
          )?.value;

          if (!csrfToken) {
            throw new Error(
              "لم يتم العثور على رمز الحماية CSRF. حدّث الصفحة وحاول مجددًا.",
            );
          }

          const payload = new URLSearchParams({
            name,
            governorate: getField("governorate"),
            area: getField("area"),
            address: getField("address"),
            instructions: instructions.value.trim(),
          });

          const response = await fetch(assistant.dataset.url, {
            method: "POST",
            credentials: "same-origin",
            headers: {
              "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
              "X-CSRFToken": csrfToken,
            },
            body: payload.toString(),
          });

          const result = await response.json();

          if (!response.ok) {
            throw new Error(result.error || "تعذّر إنشاء الوصف.");
          }

          if (!result.description) {
            throw new Error("لم يصل وصف من الخادم. حاول مرة أخرى.");
          }

          descriptionField.value = result.description;
          descriptionField.dispatchEvent(new Event("input", { bubbles: true }));
          descriptionField.dispatchEvent(
            new Event("change", { bubbles: true }),
          );

          status.textContent =
            "تم إنشاء الوصف بنجاح. يمكنك تعديله قبل حفظ المزرعة.";

          descriptionField.focus();
        } catch (error) {
          console.error("Farm AI error:", error);
          status.textContent =
            error.message || "حدث خطأ أثناء الاتصال. حاول مرة أخرى.";
        } finally {
          button.disabled = false;
          button.textContent = originalButtonText;
        }
      });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initializeFarmAI);
  } else {
    initializeFarmAI();
  }
})();
