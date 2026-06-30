const booksEl = document.querySelector("#books");
const loansEl = document.querySelector("#loans");
const searchEl = document.querySelector("#search");
const bookSelect = document.querySelector("#book-select");
const loanForm = document.querySelector("#loan-form");
const activeToggle = document.querySelector("#active-toggle");
let activeOnly = false;

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = await response.json();
  if (!response.ok) throw new Error(body.error || "Erreur API");
  return body;
}

async function loadBooks() {
  const query = encodeURIComponent(searchEl.value.trim());
  const books = await api(`/api/books?q=${query}`);
  booksEl.innerHTML = books.map(book => `
    <article class="book">
      <h3>${book.title}</h3>
      <div class="meta">${book.author_name} - ${book.category}</div>
      <div class="meta">ISBN ${book.isbn}</div>
      <div class="stock">${book.available_copies}/${book.total_copies} disponible(s)</div>
    </article>
  `).join("");
  bookSelect.innerHTML = books
    .filter(book => book.available_copies > 0)
    .map(book => `<option value="${book.id}">${book.title}</option>`)
    .join("");
}

async function loadLoans() {
  const loans = await api(`/api/loans?active=${activeOnly}`);
  loansEl.innerHTML = loans.map(loan => `
    <div class="loan-row">
      <strong>${loan.book_title}</strong>
      <span>${loan.borrower}<br><span class="meta">${loan.borrowed_at}${loan.returned_at ? ` -> ${loan.returned_at}` : ""}</span></span>
      ${loan.returned_at ? "<span class='meta'>Rendu</span>" : `<button class="secondary" data-return="${loan.id}">Retour</button>`}
    </div>
  `).join("") || "<p>Aucun emprunt.</p>";
}

searchEl.addEventListener("input", () => loadBooks().catch(alert));
activeToggle.addEventListener("click", () => {
  activeOnly = !activeOnly;
  activeToggle.textContent = activeOnly ? "Voir tous" : "Voir actifs";
  loadLoans().catch(alert);
});
loanForm.addEventListener("submit", async event => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(loanForm));
  await api("/api/loans", { method: "POST", body: JSON.stringify(data) });
  loanForm.reset();
  await loadBooks();
  await loadLoans();
});
loansEl.addEventListener("click", async event => {
  if (!event.target.dataset.return) return;
  await api(`/api/loans/${event.target.dataset.return}/return`, { method: "POST", body: "{}" });
  await loadBooks();
  await loadLoans();
});

loadBooks().then(loadLoans).catch(alert);

