// Alpine.js komponentlari va klaviatura yorliqlari.
document.addEventListener("alpine:init", () => {
  // Yorug'/qorong'i rejim, tanlov localStorage'da eslab qolinadi
  Alpine.data("theme", () => ({
    dark: localStorage.getItem("theme") === "dark",
    toggle() {
      this.dark = !this.dark;
      localStorage.setItem("theme", this.dark ? "dark" : "light");
    },
  }));
});

// "/" tugmasi qidiruv maydoniga fokus beradi
document.addEventListener("keydown", (event) => {
  if (event.key === "/" && document.activeElement?.tagName !== "INPUT") {
    const input = document.querySelector('input[type="search"]');
    if (input) {
      event.preventDefault();
      input.focus();
    }
  }
});
