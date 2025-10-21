import os
from django.db import models
from django.contrib.auth.models import User

# Represents a collection of documents uploaded at the same time.
class Folder(models.Model):
    folder_name = models.CharField(max_length=200)
    uploader = models.ForeignKey(User, on_delete=models.CASCADE)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.folder_name

# Represents a single document file within a folder.
class Document(models.Model):
    folder = models.ForeignKey(Folder, related_name='documents', on_delete=models.CASCADE)
    file = models.FileField(upload_to='documents/')
    
    filename = models.CharField(max_length=255, blank=True)
    
    extracted_content = models.JSONField(null=True, blank=True) 
    
    searchable_text = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.filename

    # --- THIS IS THE NEW, MORE ROBUST SAVE METHOD ---
    def save(self, *args, **kwargs):
        # Only try to get the filename if the file object actually exists.
        if self.file:
            self.filename = os.path.basename(self.file.name)
        super().save(*args, **kwargs)

    def get_filename(self):
        return self.filename

