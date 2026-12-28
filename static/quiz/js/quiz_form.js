document.addEventListener("DOMContentLoaded", () => {
  const container = document.getElementById("question-forms");
  const addButton = document.getElementById("add-question");
  const totalForms = document.getElementById("id_questions-TOTAL_FORMS");
  const template = document.getElementById("empty-question-template");

  if (!container || !addButton || !totalForms || !template) {
    return;
  }

  const updateNumbers = () => {
    container.querySelectorAll(".question-card:not(.d-none)").forEach((card, index) => {
      const number = card.querySelector(".question-number");
      if (number) {
        number.textContent = index + 1;
      }
    });
  };

  const bindRemoveButton = (card) => {
    const removeButton = card.querySelector(".remove-question");
    if (!removeButton) {
      return;
    }

    removeButton.addEventListener("click", () => {
      if (card.dataset.existing === "1") {
        const deleteInput = card.querySelector('input[name$="-DELETE"]');
        if (deleteInput) {
          deleteInput.checked = true;
        }
        card.classList.add("d-none");
      } else {
        card.remove();
      }
      updateNumbers();
    });
  };

  container.querySelectorAll(".question-card").forEach(bindRemoveButton);

  addButton.addEventListener("click", () => {
    const formIndex = parseInt(totalForms.value, 10);
    const html = template.innerHTML.replace(/__prefix__/g, formIndex);
    const wrapper = document.createElement("div");
    wrapper.innerHTML = html.trim();
    const card = wrapper.firstElementChild;

    if (!card) {
      return;
    }

    container.appendChild(card);
    totalForms.value = formIndex + 1;
    bindRemoveButton(card);
    updateNumbers();
    card.scrollIntoView({ behavior: "smooth", block: "center" });
  });

  updateNumbers();
});
