from django.conf import settings
from django.db import models


class Book(models.Model):
    external_id = models.CharField(max_length=120, unique=True)
    title = models.CharField(max_length=300)
    authors = models.CharField(max_length=300, blank=True)
    cover_url = models.URLField(blank=True)
    page_count = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return self.title


class UserBook(models.Model):
    class Shelf(models.TextChoices):
        WANT_TO_READ = "want_to_read", "Want to Read"
        READING = "reading", "Reading"
        READ_BEFORE = "read_before", "Read Before"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_books")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="user_books")
    shelf = models.CharField(max_length=20, choices=Shelf.choices, default=Shelf.WANT_TO_READ)
    is_paused = models.BooleanField(default=False)
    current_page = models.PositiveIntegerField(default=0)
    rating = models.PositiveSmallIntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "book")

    def __str__(self):
        return f"{self.user} - {self.book} ({self.get_shelf_display()})"


class JournalEntry(models.Model):
    class NoteType(models.TextChoices):
        REFLECTION = "reflection", "Reflection"
        QUOTE = "quote", "Quote"
        TAKEAWAY = "takeaway", "Takeaway"
        REVIEW = "review", "Review"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="journal_entries")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="journal_entries")
    title = models.CharField(max_length=200, blank=True)
    note_type = models.CharField(max_length=20, choices=NoteType.choices, default=NoteType.REFLECTION)
    page_reference = models.CharField(max_length=80, blank=True)
    content = models.TextField()
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title or f"Entry on {self.book.title}"
