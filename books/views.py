import re
import uuid
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from .models import Book, JournalEntry, UserBook
from .services import search_books


def about(request):
    return render(request, "books/about.html")


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")
    else:
        form = UserCreationForm()

    return render(request, "registration/signup.html", {"form": form})


def dashboard(request):
    if not request.user.is_authenticated:
        return redirect("about")

    user_books = UserBook.objects.filter(user=request.user).select_related("book")
    context = {
        "reading_list": user_books.filter(shelf=UserBook.Shelf.READING),
        "want_to_read_list": user_books.filter(shelf=UserBook.Shelf.WANT_TO_READ),
        "read_before_list": user_books.filter(shelf=UserBook.Shelf.READ_BEFORE),
        "recent_entries": JournalEntry.objects.filter(user=request.user).select_related("book")[:5],
    }
    return render(request, "books/dashboard.html", context)


@login_required
def search_and_add(request):
    query = request.GET.get("q", "").strip()
    results = search_books(query, limit=10) if query else []

    existing_by_ext_id = {}
    existing_by_title = {}
    for ub in UserBook.objects.filter(user=request.user).select_related("book"):
        shelf_label = ub.get_shelf_display()
        existing_by_ext_id[ub.book.external_id] = shelf_label
        existing_by_title[ub.book.title.strip().lower()] = shelf_label

    for item in results:
        item["existing_shelf"] = (
            existing_by_ext_id.get(item["external_id"])
            or existing_by_title.get(item["title"].strip().lower())
            or ""
        )

    if request.method == "POST":
        external_id = request.POST.get("external_id", "").strip() or f"manual:{uuid.uuid4().hex[:12]}"
        title = request.POST.get("title", "").strip()
        authors = request.POST.get("authors", "").strip()
        cover_url = request.POST.get("cover_url", "").strip()
        shelf = request.POST.get("shelf", UserBook.Shelf.WANT_TO_READ)
        raw_pages = request.POST.get("page_count", "").strip()
        page_count = int(raw_pages) if raw_pages.isdigit() and int(raw_pages) > 0 else None

        if title:
            book, _ = Book.objects.get_or_create(
                external_id=external_id,
                defaults={
                    "title": title,
                    "authors": authors,
                    "cover_url": cover_url,
                    "page_count": page_count,
                },
            )
            UserBook.objects.update_or_create(
                user=request.user,
                book=book,
                defaults={
                    "shelf": shelf,
                    "is_paused": False,
                },
            )
            return redirect("dashboard")

    return render(request, "books/search.html", {"query": query, "results": results})


@login_required
def book_detail(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    user_book = get_object_or_404(UserBook, user=request.user, book=book)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "update_shelf":
            new_shelf = request.POST.get("shelf", user_book.shelf)
            user_book.shelf = new_shelf
            user_book.is_paused = (
                request.POST.get("is_paused") == "on"
                if new_shelf == UserBook.Shelf.READING
                else False
            )
            raw_page = request.POST.get("current_page", "").strip()
            if raw_page.isdigit():
                user_book.current_page = int(raw_page)
            raw_rating = request.POST.get("rating", "").strip()
            user_book.rating = int(raw_rating) if raw_rating in {"1", "2", "3", "4", "5"} else None
            user_book.save()
            return redirect("book_detail", book_id=book.id)

        if action == "remove_book":
            JournalEntry.objects.filter(user=request.user, book=book).delete()
            user_book.delete()
            if not UserBook.objects.filter(book=book).exists():
                book.delete()
            return redirect("dashboard")

        if action == "add_entry":
            content = request.POST.get("content", "").strip()
            note_type = request.POST.get("note_type", JournalEntry.NoteType.REFLECTION)
            if note_type not in dict(JournalEntry.NoteType.choices):
                note_type = JournalEntry.NoteType.REFLECTION
            if content:
                JournalEntry.objects.create(
                    user=request.user,
                    book=book,
                    title=request.POST.get("title", "").strip(),
                    note_type=note_type,
                    page_reference=request.POST.get("page_reference", "").strip(),
                    content=content,
                    is_public=request.POST.get("is_public") == "on",
                )
            return redirect("book_detail", book_id=book.id)

        if action == "edit_entry":
            entry_id = request.POST.get("entry_id")
            entry = get_object_or_404(JournalEntry, id=entry_id, user=request.user, book=book)
            content = request.POST.get("content", "").strip()
            note_type = request.POST.get("note_type", entry.note_type)
            if note_type not in dict(JournalEntry.NoteType.choices):
                note_type = JournalEntry.NoteType.REFLECTION
            if content:
                entry.title = request.POST.get("title", "").strip()
                entry.note_type = note_type
                entry.page_reference = request.POST.get("page_reference", "").strip()
                entry.content = content
                entry.is_public = request.POST.get("is_public") == "on"
                entry.save()
            return redirect("book_detail", book_id=book.id)

        if action == "delete_entry":
            entry_id = request.POST.get("entry_id")
            entry = get_object_or_404(JournalEntry, id=entry_id, user=request.user, book=book)
            entry.delete()
            return redirect("book_detail", book_id=book.id)

    entries = JournalEntry.objects.filter(user=request.user, book=book)
    return render(
        request,
        "books/book_detail.html",
        {
            "book": book,
            "user_book": user_book,
            "entries": entries,
            "note_types": JournalEntry.NoteType.choices,
        },
    )


@login_required
def export_book_markdown(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    user_book = get_object_or_404(UserBook, user=request.user, book=book)
    entries = list(JournalEntry.objects.filter(user=request.user, book=book).order_by("created_at"))

    lines = [
        f"# {book.title}",
        "",
        f"- **Author(s):** {book.authors or 'Unknown'}",
        f"- **Shelf:** {user_book.get_shelf_display()}",
        f"- **Status:** {'Paused / Dropped' if user_book.is_paused else 'Active'}",
        f"- **Current Page:** {user_book.current_page}" + (f" / {book.page_count}" if book.page_count else ""),
    ]
    if user_book.rating:
        lines.append(f"- **Rating:** {user_book.rating}/5")

    lines.extend(["", "## Journal & Blog Entries", ""])
    if not entries:
        lines.append("_No journal entries recorded yet._")
    else:
        for entry in entries:
            heading = entry.title or "Journal Note"
            meta_bits = [entry.get_note_type_display()]
            if entry.page_reference:
                meta_bits.append(entry.page_reference)
            meta_bits.append(entry.created_at.strftime("%b %d, %Y"))
            lines.append(f"### {heading}")
            lines.append(f"*{' · '.join(meta_bits)}*")
            lines.append("")
            lines.append(entry.content)
            lines.append("")

    safe_slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", book.title.lower()).strip("-") or "book-notes"
    response = HttpResponse("\n".join(lines), content_type="text/markdown; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{safe_slug}-notes.md"'
    return response


def public_post(request, entry_id):
    entry = get_object_or_404(JournalEntry, id=entry_id, is_public=True)
    word_count = len((entry.content or "").split())
    read_minutes = max(1, round(word_count / 200))
    return render(
        request,
        "books/public_post.html",
        {"entry": entry, "word_count": word_count, "read_minutes": read_minutes},
    )
