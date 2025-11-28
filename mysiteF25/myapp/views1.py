from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from .models import Publisher, Book

def index(request):
    response = HttpResponse()
    # Books ordered by primary key (id)
    booklist = Book.objects.all().order_by('id')[:10]
    response.write('<p>List of available books:</p>')
    for book in booklist:
        response.write(f'<p>{book.id}: {book}</p>')

    # Publishers ordered by descending city name, showing "name — city"
    response.write('<br><p>Publishers (sorted by city desc):</p>')
    publisherlist = Publisher.objects.all().order_by('-city')
    for pub in publisherlist:
        response.write(f'<p>{pub.name} — {pub.city}</p>')

    return response

def about(request):
    return HttpResponse("This is an eBook APP.")

def detail(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    title = book.title.upper()
    price = f"${book.price}"
    publisher = book.publisher.name if book.publisher else "Unknown"
    html = f"<h3>{title}</h3><p>Price: {price}</p><p>Publisher: {publisher}</p>"
    return HttpResponse(html)
