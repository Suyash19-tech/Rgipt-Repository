from django.contrib import admin
from .models import Document

# This line tells the Django admin site to show the Document model.
admin.site.register(Document)

