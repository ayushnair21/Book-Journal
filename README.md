# Book Journal

A personal reading tracker and book journaling web application built with **Django**, featuring Google Books API search, three-shelf library management, page-anchored notes, shareable public blog posts, Markdown export, and a glassmorphism UI with daytime and nighttime meadow themes.

## Features

- **Three-Shelf Library Management:** Organize books across **Reading**, **Want to Read**, and **Read Before**, track current page progress, rate finished reads (1–5), and mark books as **Paused / Dropped mid-way**.
- **Google Books API Integration:** Search by title, author, or ISBN with cover previews, publication year, page counts, existing-shelf indicators, and a manual book entry fallback.
- **Structured Journal & Public Blog Posts:** Write notes tagged by type (**Reflection**, **Quote**, **Takeaway**, **Review**) and anchored to specific pages or chapters. Toggle any entry to **Public** to generate a clean, read-only shareable post with estimated reading time and one-click link copying.
- **Markdown Export:** Download all metadata and chronological journal entries for any book as a formatted \.md\ file.
- **Dual Glassmorphism Themes:** Switch between light (daytime meadow) and dark (starry night meadow) modes with frosted-glass cards and a floating squircle navigation bar.

## Tech Stack

- **Backend:** Python, Django, SQLite
- **External API:** Google Books Volumes API (equests\, \python-dotenv\)
- **Frontend:** Django Templates, Vanilla CSS (Glassmorphism, CSS Custom Properties), Vanilla JavaScript

## Local Setup

1. **Clone the repository:**
   \\ash
   git clone [https://github.com/ayushnair21/Book-Journal.git](https://github.com/ayushnair21/Book-Journal.git)
   cd Book-Journal
   \
2. **Create and activate a virtual environment:**
   \\ash
   python -m venv venv
   # Windows (PowerShell):
   .\\venv\\Scripts\\Activate.ps1
   # macOS / Linux:
   source venv/bin/activate
   \
3. **Install dependencies:**
   \\ash
   pip install django requests python-dotenv
   \
4. **Configure environment variables:**
   Create a \.env\ file in the root directory and add your keys:
   \\env
   SECRET_KEY=your-django-secret-key
   DEBUG=True
   GOOGLE_BOOKS_API_KEY=your-google-books-api-key
   \
5. **Run migrations and create a user account:**
   \\ash
   python manage.py migrate
   python manage.py createsuperuser
   \
6. **Start the development server:**
   \\ash
   python manage.py runserver
   \   Open \[http://127.0.0.1:8000/](http://127.0.0.1:8000/)\ in your browser.
