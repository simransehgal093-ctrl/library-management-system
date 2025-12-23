

function issueBook() {
  fetch("http://127.0.0.1:5000/issue", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      user_id: document.getElementById("user_id").value,
      book_id: document.getElementById("book_id").value
    })
  })
  .then(res => res.json())
  .then(data => document.getElementById("result").innerText = data.message);
}

function returnBook() {
  fetch("http://127.0.0.1:5000/return", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      issue_id: document.getElementById("issue_id").value
    })
  })
  .then(res => res.json())
  .then(data => document.getElementById("result").innerText = "Fine: ₹" + data.fine);
}

function reserveBook() {
  fetch("http://127.0.0.1:5000/reserve", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      user_id: document.getElementById("user_id").value,
      book_id: document.getElementById("book_id").value
    })
  })
  .then(res => res.json())
  .then(data => document.getElementById("result").innerText = data.message);
}
function loadAvailability() {



  fetch("http://127.0.0.1:5000/availability")
    .then(res => res.json())
    .then(data => {
      let output = "";
      data.forEach(book => {
        output += `
          <p style="color:white">
            📘 ${book.title} |
            Available: ${book.available_copies}
          </p>`;
      });
      document.getElementById("result").innerHTML = output;
    });


}
window.onload = loadAvailability;
