import os
import io
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q

# --- UPDATE THIS IMPORT LINE ---
from .forms import FolderUploadForm, UserRegisterForm
from .models import Folder, Document

# --- Text Extraction Libraries ---
import fitz
from pptx import Presentation
from docx import Document as DocxDocument
from PIL import Image
import pytesseract


# --- THIS IS THE NEW REGISTRATION VIEW (STEP 2) ---
def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save() # This securely creates the new user and hashes the password
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login') # We will create this URL name in the next steps
    else:
        form = UserRegisterForm()
    return render(request, 'repository/register.html', {'form': form})


# --- The Smart Text Extractor ---
def smart_text_extractor(file):
    """
    Identifies file type and uses the correct library to extract text.
    It now handles PDFs, DOCX, PPTX, Images (OCR), and TXT files.
    """
    filename = file.name.lower()
    
    if filename.endswith(('.mp3', '.wav', '.aac', '.mp4', '.mov', '.avi')):
        return [], ""

    full_text_list = []
    content_by_page = []
    try:
        file_bytes = file.read()
        file.seek(0)
        
        if filename.endswith('.pdf'):
            with fitz.open(stream=file_bytes, filetype="pdf") as doc:
                for page_num, page in enumerate(doc):
                    page_text = page.get_text("text")
                    for img in page.get_images(full=True):
                        xref = img[0]
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        try:
                            image = Image.open(io.BytesIO(image_bytes))
                            page_text += "\n" + pytesseract.image_to_string(image)
                        except Exception: continue
                    full_text_list.append(page_text)
                    content_by_page.append({'page': page_num + 1, 'content': page_text})
        
        elif filename.endswith('.docx'):
            doc = DocxDocument(io.BytesIO(file_bytes))
            for para in doc.paragraphs: full_text_list.append(para.text)
            content_by_page = [{'page': 1, 'content': "\n".join(full_text_list)}]
        elif filename.endswith('.pptx'):
            prs = Presentation(io.BytesIO(file_bytes))
            for slide in prs.slides:
                slide_text = []
                for shape in slide.shapes:
                    if hasattr(shape, "text"): slide_text.append(shape.text)
                full_text_list.append("\n".join(slide_text))
            content_by_page = [{'page': 1, 'content': "\n".join(full_text_list)}]
        elif filename.endswith(('.png', '.jpg', '.jpeg')):
            image = Image.open(io.BytesIO(file_bytes))
            ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            words_with_coords = []
            for i in range(len(ocr_data['text'])):
                if int(ocr_data['conf'][i]) > 60:
                    word_text = ocr_data['text'][i].strip()
                    if word_text:
                        full_text_list.append(word_text)
                        words_with_coords.append({'text': word_text, 'left': ocr_data['left'][i], 'top': ocr_data['top'][i], 'width': ocr_data['width'][i], 'height': ocr_data['height'][i]})
            content_by_page = words_with_coords
        elif filename.endswith('.txt'):
            text = file_bytes.decode('utf-8', errors='ignore')
            full_text_list.append(text)
            content_by_page = [{'page': 1, 'content': text}]

        return content_by_page, " ".join(full_text_list)
    except Exception as e:
        print(f"!!! CRITICAL ERROR processing file {file.name}: {e}")
        return [], ""


# --- The "My Documents" Dashboard View ---
@login_required
def my_documents(request):
    folders = Folder.objects.filter(uploader=request.user).order_by('-uploaded_at')
    return render(request, 'repository/my_documents.html', {'folders': folders})


# --- The Main Upload View ---
@login_required
def upload_folder(request):
    if request.method == 'POST':
        form = FolderUploadForm(request.POST, request.FILES)
        files = request.FILES.getlist('files')
        if form.is_valid() and len(files) > 0:
            folder = Folder.objects.create(folder_name=form.cleaned_data['folder_name'], uploader=request.user)
            for f in files:
                content_by_page, full_text = smart_text_extractor(f)
                Document.objects.create(folder=folder, file=f, extracted_content=content_by_page, searchable_text=full_text)
            messages.success(request, f"Successfully uploaded collection: {folder.folder_name}")
            return redirect('my_documents')
    else:
        form = FolderUploadForm()
    return render(request, 'repository/upload_folder.html', {'form': form})


# --- The Upgraded Search Logic ---
def search_results(request):
    query = request.GET.get('q')
    documents = []
    if query:
        documents = Document.objects.filter(
            Q(searchable_text__icontains=query) | Q(filename__icontains=query)
        ).distinct()
    context = {'documents': documents, 'query': query}
    return render(request, 'repository/search_results.html', context)


# --- The Upgraded Document Viewer ---
@login_required
def document_viewer(request, doc_id):
    document = get_object_or_404(Document, pk=doc_id)
    filename = document.file.name.lower()

    if filename.endswith('.pdf'):
        return render(request, 'repository/document_viewer.html', {'document': document})
    elif filename.endswith(('.png', '.jpg', '.jpeg')):
        return render(request, 'repository/image_viewer.html', {'document': document})
    elif filename.endswith('.txt'):
        return render(request, 'repository/text_viewer.html', {'document': document})
        
    elif filename.endswith(('.mp3', '.wav', '.aac', '.mp4', '.mov', '.avi')):
        return render(request, 'repository/media_viewer.html', {'document': document})

    else:
        return render(request, 'repository/download_fallback.html', {'document': document})

# --- The Delete Function ---
@login_required
def delete_document(request, doc_id):
    document = get_object_or_404(Document, pk=doc_id)
    
    if document.folder.uploader == request.user:
        document.file.delete(save=False)
        document.delete()
        messages.success(request, f"Successfully deleted document: {document.filename}")
    else:
        messages.error(request, "You do not have permission to delete this document.")
        
    return redirect('my_documents')

