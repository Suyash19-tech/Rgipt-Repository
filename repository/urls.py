from django.urls import path
from . import views

# This is a list of all pages within your repository app
urlpatterns = [
    # e.g., /repo/upload/
    path('upload/', views.upload_folder, name='upload_folder'),
    
    # e.g., /repo/search/
    path('search/', views.search_results, name='search_results'),
    
    # e.g., /repo/my-documents/
    path('my-documents/', views.my_documents, name='my_documents'),
    
    # e.g., /repo/view/12/ (where 12 is the document ID)
    path('view/<int:doc_id>/', views.document_viewer, name='document_viewer'),

    # e.g., /repo/delete/12/
    path('delete/<int:doc_id>/', views.delete_document, name='delete_document'),
]

