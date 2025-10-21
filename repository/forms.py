from django import forms
from django.contrib.auth.forms import UserCreationForm
# This is a custom form field that is specifically designed to handle
# multiple file uploads. It's the robust, correct way to do this in Django.
class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result

# Now we use our new custom field in the form.
class FolderUploadForm(forms.Form):
    folder_name = forms.CharField(
        max_length=200, 
        required=True, 
        label="Folder Name"
    )
    # This field now correctly handles multiple files.
    files = MultipleFileField(label="Select Files")

class UserRegisterForm(UserCreationForm):
    # We can add more fields here later if we want, like email, first name, etc.
    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields

