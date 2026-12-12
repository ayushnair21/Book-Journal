from django.contrib import admin
from .models import Book, JournalEntry, UserBook

admin.site.register(Book)
admin.site.register(UserBook)
admin.site.register(JournalEntry)
