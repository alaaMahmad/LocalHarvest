(() => {
  "use strict";

  async function postForm(url, form, values) {
    if (!url) {
      throw new Error("رابط خدمة الذكاء الاصطناعي غير مضبوط.");
    }

    const csrfToken = form.querySelector('[name="csrfmiddlewaretoken"]')?.value;

    if (!csrfToken) {
      throw new Error(
        "لم يتم العثور على رمز الحماية CSRF. حدّث الصفحة وحاول مجددًا.",
      );
    }

    const response = await fetch(url, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
        "X-CSRFToken": csrfToken,
        "X-Requested-With": "XMLHttpRequest",
      },
      body: new URLSearchParams(values).toString(),
    });

    let data;

    try {
      data = await response.json();
    } catch {
      throw new Error(
        "أعاد الخادم استجابة غير مفهومة. تحقق من إعدادات الخادم.",
      );
    }

    if (!response.ok) {
      throw new Error(
        data.error || `تعذّر تنفيذ الطلب (HTTP ${response.status}).`,
      );
    }

    return data;
  }

  function getValue(form, name) {
    return form.querySelector(`[name="${name}"]`)?.value?.trim() || "";
  }

  function setFieldValue(field, value) {
    field.value = value;
    field.dispatchEvent(new Event("input", { bubbles: true }));
    field.dispatchEvent(new Event("change", { bubbles: true }));
  }

  // مساعد وصف المزرعة
  function initializeFarmAI() {
    document.querySelectorAll("[data-ai-farm]").forEach((assistant) => {
      if (assistant.dataset.aiInitialized === "true") return;

      const form = assistant.closest("form");
      const button = assistant.querySelector("[data-ai-generate]");
      const status = assistant.querySelector("[data-ai-status]");
      const instructions = assistant.querySelector('[name="ai_instructions"]');

      if (!form || !button || !status || !instructions) {
        console.error("عناصر مساعد المزرعة غير مكتملة.");
        return;
      }

      assistant.dataset.aiInitialized = "true";

      button.addEventListener("click", async () => {
        const name = getValue(form, "name");
        const descriptionField = form.querySelector('[name="description"]');

        if (!name) {
          status.textContent = "أدخل اسم المزرعة أولًا.";
          form.querySelector('[name="name"]')?.focus();
          return;
        }

        if (!descriptionField) {
          status.textContent = "لم يتم العثور على حقل وصف المزرعة.";
          return;
        }

        const originalText = button.innerHTML;
        button.disabled = true;
        status.textContent = "جارٍ إنشاء الوصف، يرجى الانتظار...";

        try {
          const data = await postForm(assistant.dataset.url, form, {
            name,
            governorate: getValue(form, "governorate"),
            area: getValue(form, "area"),
            address: getValue(form, "address"),
            instructions: instructions.value.trim(),
          });

          if (!data.description) {
            throw new Error("لم يصل وصف من الخادم. حاول مرة أخرى.");
          }

          setFieldValue(descriptionField, data.description);

          status.textContent =
            "تم إنشاء الوصف بنجاح. يمكنك تعديله قبل حفظ المزرعة.";

          descriptionField.focus();
        } catch (error) {
          console.error("Farm AI error:", error);
          status.textContent =
            error.message || "حدث خطأ أثناء الاتصال. حاول مرة أخرى.";
        } finally {
          button.disabled = false;
          button.innerHTML = originalText;
        }
      });
    });
  }

  // مساعد وصف المحصول
  function initializeProduceAI() {
    document.querySelectorAll("[data-ai-produce]").forEach((assistant) => {
      if (assistant.dataset.aiInitialized === "true") return;

      const form = assistant.closest("form");
      const button = assistant.querySelector("[data-ai-produce-generate]");
      const status = assistant.querySelector("[data-ai-produce-status]");
      const instructions = assistant.querySelector('[name="ai_instructions"]');

      if (!form || !button || !status || !instructions) {
        console.error("عناصر مساعد المحصول غير مكتملة.");
        return;
      }

      assistant.dataset.aiInitialized = "true";

      button.addEventListener("click", async () => {
        const name = getValue(form, "name");
        const descriptionField = form.querySelector('[name="description"]');

        if (!name) {
          status.textContent = "أدخل اسم المحصول أولًا.";
          form.querySelector('[name="name"]')?.focus();
          return;
        }

        if (!descriptionField) {
          status.textContent = "لم يتم العثور على حقل وصف المحصول.";
          return;
        }

        const originalText = button.innerHTML;
        button.disabled = true;
        status.textContent = "جارٍ إنشاء وصف المحصول، يرجى الانتظار...";

        try {
          const data = await postForm(assistant.dataset.url, form, {
            name,
            category: getValue(form, "category"),
            price: getValue(form, "price"),
            unit: getValue(form, "unit"),
            season: getValue(form, "season"),
            instructions: instructions.value.trim(),
          });

          if (!data.description) {
            throw new Error("لم يصل وصف من الخادم. حاول مرة أخرى.");
          }

          setFieldValue(descriptionField, data.description);

          status.textContent = "تم إنشاء الوصف بنجاح. يمكنك تعديله قبل الحفظ.";

          descriptionField.focus();
        } catch (error) {
          console.error("Produce AI error:", error);
          status.textContent =
            error.message || "حدث خطأ أثناء الاتصال. حاول مرة أخرى.";
        } finally {
          button.disabled = false;
          button.innerHTML = originalText;
        }
      });
    });
  }

  // مساعد اقتراح تصنيف المحصول
  function initializeCategoryAI() {
    // يجب أن تكون data-ai-category على الزر نفسه.
    document.querySelectorAll("button[data-ai-category]").forEach((button) => {
      if (button.dataset.aiInitialized === "true") return;

      button.dataset.aiInitialized = "true";

      button.addEventListener("click", async () => {
        const form = button.closest("form");

        if (!form) {
          console.error("لم يتم العثور على نموذج المحصول.");
          return;
        }

        const group = button.closest(".produce-form-group") || form;

        const status =
          group.querySelector("[data-ai-category-status]") ||
          form.querySelector("[data-ai-category-status]");

        const categoryField = form.querySelector('[name="category"]');

        const nameField = form.querySelector('[name="name"]');

        const descriptionField = form.querySelector('[name="description"]');

        if (!categoryField) {
          if (status) {
            status.textContent = "لم يتم العثور على خانة التصنيف.";
          }
          return;
        }

        if (!nameField || !nameField.value.trim()) {
          if (status) {
            status.textContent = "أدخل اسم المحصول أولًا.";
          }

          nameField?.focus();
          return;
        }

        const originalText = button.innerHTML;

        button.disabled = true;

        button.innerHTML =
          '<i class="bi bi-hourglass-split"></i> جارٍ اقتراح التصنيف...';

        if (status) {
          status.textContent = "يحلل الذكاء الاصطناعي اسم المحصول...";
        }

        try {
          const values = {
            name: nameField.value.trim(),
          };

          if (descriptionField?.value.trim()) {
            values.description = descriptionField.value.trim();
          }

          const data = await postForm(button.dataset.url, form, values);

          const suggestedCategory = String(
            data.category || data.suggestion || "",
          ).trim();

          if (!suggestedCategory) {
            throw new Error("لم يُرجع الذكاء الاصطناعي اسم تصنيف صالحًا.");
          }

          if (categoryField.tagName === "SELECT") {
            let option = Array.from(categoryField.options).find(
              (item) =>
                item.value.trim().toLocaleLowerCase() ===
                  suggestedCategory.toLocaleLowerCase() ||
                item.text.trim().toLocaleLowerCase() ===
                  suggestedCategory.toLocaleLowerCase(),
            );

            if (!option) {
              option = new Option(suggestedCategory, suggestedCategory);

              categoryField.add(option);
            }

            setFieldValue(categoryField, option.value);
          } else {
            setFieldValue(categoryField, suggestedCategory);
          }

          if (status) {
            status.textContent =
              data.matched === true
                ? `تم اختيار التصنيف الموجود: ${suggestedCategory}`
                : `التصنيف المقترح: ${suggestedCategory}. وهذه هي اول مره يظهر هذا التصنيف على الموقع`;
          }
        } catch (error) {
          console.error("Category AI error:", error);

          if (status) {
            status.textContent =
              error.message || "حدث خطأ أثناء اقتراح التصنيف. حاول مرة أخرى.";
          }
        } finally {
          button.disabled = false;
          button.innerHTML = originalText;
        }
      });
    });
  }

  // مساعد وصف المهمة الزراعية
  function initializeOpportunityAI() {
    document.querySelectorAll("[data-ai-opportunity]").forEach((assistant) => {
      if (assistant.dataset.aiInitialized === "true") return;

      const form = assistant.closest("form");
      const button = assistant.querySelector("[data-ai-opportunity-generate]");
      const status = assistant.querySelector("[data-ai-opportunity-status]");
      const instructions = assistant.querySelector('[name="ai_instructions"]');

      if (!form || !button || !status || !instructions) {
        console.error("عناصر مساعد وصف المهمة غير مكتملة.");
        return;
      }

      assistant.dataset.aiInitialized = "true";
      button.addEventListener("click", async () => {
        const title = getValue(form, "title");
        const descriptionField = form.querySelector('[name="description"]');

        if (!title) {
          status.textContent = "أدخل عنوان المهمة أولًا.";
          form.querySelector('[name="title"]')?.focus();
          return;
        }
        if (!descriptionField) {
          status.textContent = "لم يتم العثور على حقل وصف المهمة.";
          return;
        }

        const originalText = button.innerHTML;
        button.disabled = true;
        status.textContent = "جارٍ إنشاء وصف المهمة، يرجى الانتظار...";

        try {
          const data = await postForm(assistant.dataset.url, form, {
            title,
            opportunity_type: getValue(form, "opportunity_type"),
            date: getValue(form, "date"),
            start_time: getValue(form, "start_time"),
            duration_hours: getValue(form, "duration_hours"),
            reward_amount: getValue(form, "reward_amount"),
            capacity: getValue(form, "capacity"),
            governorate: getValue(form, "governorate"),
            area: getValue(form, "area"),
            instructions: instructions.value.trim(),
          });

          if (!data.description)
            throw new Error("لم يصل وصف من الخادم. حاول مرة أخرى.");
          setFieldValue(descriptionField, data.description);
          status.textContent =
            "تم إنشاء وصف المهمة بنجاح. يمكنك تعديله قبل حفظ الفرصة.";
          descriptionField.focus();
        } catch (error) {
          console.error("Opportunity AI error:", error);
          status.textContent =
            error.message || "حدث خطأ أثناء الاتصال. حاول مرة أخرى.";
        } finally {
          button.disabled = false;
          button.innerHTML = originalText;
        }
      });
    });
  }

  function initializeAI() {
    initializeFarmAI();
    initializeProduceAI();
    initializeCategoryAI();
    initializeOpportunityAI();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initializeAI, {
      once: true,
    });
  } else {
    initializeAI();
  }
})();

(function () {
  function initializeProfileEdit() {
    const form = document.getElementById("profile-edit-form");

    if (!form) return;

    const message = document.getElementById("profile-form-message");
    const saveButton = document.getElementById("profile-save-button");

    form.addEventListener("submit", async function (event) {
      event.preventDefault();

      message.hidden = true;
      message.className = "profile-form-message";

      form.querySelectorAll("[data-error-for]").forEach(function (element) {
        element.textContent = "";
      });

      saveButton.disabled = true;
      const originalButtonText = saveButton.innerHTML;
      saveButton.textContent = "جارٍ الحفظ...";

      try {
        const response = await fetch(form.action, {
          method: "POST",
          body: new FormData(form),
          headers: {
            "X-Requested-With": "XMLHttpRequest",
          },
          credentials: "same-origin",
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
          Object.entries(data.errors || {}).forEach(function ([field, errors]) {
            const errorElement = form.querySelector(
              '[data-error-for="' + field + '"]',
            );

            if (errorElement) {
              errorElement.textContent = errors.join(" ");
            }
          });

          message.textContent =
            data.message ||
            "تعذر حفظ التعديلات. تحقق من البيانات وحاول مجددًا.";

          message.classList.add("is-error");
          message.hidden = false;
          return;
        }

        message.textContent = data.message;
        message.classList.add("is-success");
        message.hidden = false;

        const navbarUsername = document.getElementById("navbar-username");

        if (navbarUsername) {
          navbarUsername.textContent = data.username;
        }
      } catch (error) {
        message.textContent = "حدث خطأ في الاتصال. يرجى المحاولة مرة أخرى.";

        message.classList.add("is-error");
        message.hidden = false;
      } finally {
        saveButton.disabled = false;
        saveButton.innerHTML = originalButtonText;
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initializeProfileEdit, {
      once: true,
    });
  } else {
    initializeProfileEdit();
  }
})();
