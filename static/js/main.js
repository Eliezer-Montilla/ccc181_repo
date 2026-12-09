// Stop double joining: disable the button once the form is submitted.
const joinForm = document.getElementById("join-form");
if (joinForm) {
  joinForm.addEventListener("submit", () => {
    const button = joinForm.querySelector("button[type=submit]");
    // Disable after the submit event finishes so the form still posts.
    setTimeout(() => {
      button.disabled = true;
      button.textContent = "Getting your ticket…";
    }, 0);
  });
}
