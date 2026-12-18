
from flask import Flask, render_template_string, request, redirect
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("library.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT,
            quantity INTEGER NOT NULL DEFAULT 1
        )
    """)
    conn.commit()
    conn.close()

init_db()

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Library Management System</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
*{box-sizing:border-box}
body{margin:0;font-family:Arial;background:#f1f5f9;color:#1e293b}
header{background:#172554;color:white;padding:25px;text-align:center}
.container{max-width:1000px;margin:30px auto;padding:15px}
.card{background:white;padding:22px;border-radius:12px;
box-shadow:0 3px 12px #0001;margin-bottom:20px}
input{padding:12px;border:1px solid #cbd5e1;border-radius:6px;
margin:5px;width:22%}
button{padding:12px 18px;background:#2563eb;color:white;
border:0;border-radius:6px;cursor:pointer}
table{width:100%;border-collapse:collapse}
th,td{padding:13px;text-align:left;border-bottom:1px solid #ddd}
th{background:#e2e8f0}
.delete{background:#dc2626}
.search{width:100%;margin:10px 0}
@media(max-width:650px){
input{width:100%}
table{font-size:12px}
th,td{padding:7px}
}
</style>
</head>
<body>
<header>
<h1>📚 Library Management System</h1>
<p>Manage Your Library Books Easily</p>
</header>
<div class="container">
<div class="card">
<h2>Add New Book</h2>
<form method="POST" action="/add">
<input name="title" placeholder="Book Title" required>
<input name="author" placeholder="Author Name" required>
<input name="category" placeholder="Category">
<input name="quantity" type="number" min="1"
placeholder="Quantity" required>
<button type="submit">Add Book</button>
</form>
</div>

<div class="card">
<h2>Available Books</h2>
<input class="search" id="search" placeholder="Search books..."
onkeyup="searchBooks()">
<table id="books">
<tr><th>ID</th><th>Title</th><th>Author</th>
<th>Category</th><th>Quantity</th><th>Action</th></tr>
{% for book in books %}
<tr>
<td>{{book.id}}</td>
<td>{{book.title}}</td>
<td>{{book.author}}</td>
<td>{{book.category}}</td>
<td>{{book.quantity}}</td>
<td><form method="POST" action="/delete/{{book.id}}">
<button class="delete">Delete</button></form></td>
</tr>
{% endfor %}
</table>
</div>
</div>
<script>
function searchBooks(){
let q=document.getElementById("search").value.toLowerCase();
let rows=document.querySelectorAll("#books tr");
rows.forEach((row,i)=>{
if(i>0) row.style.display=row.innerText.toLowerCase().includes(q)?"":"none";
});
}
</script>
</body>
</html>
"""

@app.route("/")
def home():
    conn = get_db()
    books = conn.execute("SELECT * FROM books ORDER BY id DESC").fetchall()
    conn.close()
    return render_template_string(HTML, books=books)

@app.route("/add", methods=["POST"])
def add_book():
    title = request.form["title"].strip()
    author = request.form["author"].strip()
    category = request.form.get("category", "").strip()
    quantity = int(request.form["quantity"])

    if title and author and quantity > 0:
        conn = get_db()
        conn.execute(
            "INSERT INTO books (title, author, category, quantity) VALUES (?, ?, ?, ?)",
            (title, author, category, quantity)
        )
        conn.commit()
        conn.close()

    return redirect("/")

@app.route("/delete/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    conn = get_db()
    conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
