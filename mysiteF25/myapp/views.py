from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from django.db.models import Avg

import random

from .models import Publisher, Book, Member, Order, Review
from .forms import FeedbackForm, SearchForm, OrderForm, ReviewForm
from django.template import TemplateDoesNotExist

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(username=username, password=password)

        if user:
            if user.is_active:
                login(request, user)

                # Store current login time in the session
                request.session['last_login'] = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
                # Session expires in 1 hour (3600 seconds)
                request.session.set_expiry(3600)

                return HttpResponseRedirect(reverse('myapp:index'))
            else:
                return HttpResponse('Your account is disabled.')
        else:
            return HttpResponse('Invalid login details.')
    else:
        return render(request, 'myapp/login.html')


@login_required
def user_logout(request):
    logout(request)
    return HttpResponseRedirect(reverse('myapp:index'))
@login_required
def chk_reviews(request, book_id):
    # Check if the logged in user is a Member
    is_member = Member.objects.filter(id=request.user.id).exists()
    if not is_member:
        # Not a registered member
        return render(
            request,
            'myapp/chk_reviews.html',
            {'message': 'You are not a registered member!'}
        )

    # User is a member: find the book
    book = get_object_or_404(Book, pk=book_id)

    # Compute average rating for this book
    avg = Review.objects.filter(book=book).aggregate(Avg('rating'))['rating__avg']

    if avg is None:
        context = {
            'book': book,
            'message': 'There are no reviews submitted for this book yet.'
        }
    else:
        context = {
            'book': book,
            'avg_rating': avg
        }

    return render(request, 'myapp/chk_reviews.html', context)

def review(request):
    print("DEBUG: review() view was called")

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            rating = form.cleaned_data['rating']
            if rating < 1 or rating > 5:
                messages.error(request, 'Rating must be between 1 and 5!')
                return render(request, 'myapp/review.html', {'form': form})

            review_obj = form.save()
            book = review_obj.book
            book.num_reviews = (book.num_reviews or 0) + 1
            book.save(update_fields=['num_reviews'])
            messages.success(request, 'Thank you for submitting your review!')
            return redirect('myapp:index')
        else:
            return render(request, 'myapp/review.html', {'form': form})
    else:
        form = ReviewForm()
        return render(request, 'myapp/review.html', {'form': form})

def about(request):
    # Check for existing cookie
    lucky_num = request.COOKIES.get('lucky_num')

    if lucky_num is None:
        # Generate random number between 1 and 100
        lucky_num = random.randint(1, 100)

    # Render template with the lucky number
    response = render(request, 'myapp/about.html', {'mynum': lucky_num})

    # Set (or refresh) the cookie, expires after 5 minutes (300 seconds)
    response.set_cookie('lucky_num', lucky_num, max_age=300)

    return response

def detail(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    return render(request, 'myapp/detail.html', {'book': book})

def getFeedback(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.cleaned_data['feedback']
            if feedback == 'B':
                choice = 'You prefer to borrow books.'
            elif feedback == 'P':
                choice = 'You prefer to purchase books.'
            else:
                choice = 'No preference selected.'
            return render(request, 'myapp/fb_results.html', {'choice': choice})
        else:
            return HttpResponse('Invalid data')
    else:
        form = FeedbackForm()
        return render(request, 'myapp/feedback.html', {'form': form})
def findbooks(request):
    if request.method == 'POST':
        form = SearchForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data.get('name', '')
            category = form.cleaned_data.get('category')
            max_price = form.cleaned_data.get('max_price')

            # Example in-memory "database" of books
            books = [
                {'title': 'The Great Gatsby', 'category': 'fiction', 'price': 15},
                {'title': '1984', 'category': 'fiction', 'price': 10},
                {'title': 'Clean Code', 'category': 'technology', 'price': 30},
                {'title': 'A Brief History of Time', 'category': 'science', 'price': 25},
                {'title': 'Sapiens', 'category': 'history', 'price': 20},
            ]

            # Filter based on instructions:
            # - Always: price <= max_price
            # - If category selected: match category as well
            if category:
                booklist = [
                    b['title'] for b in books
                    if b['category'] == category and b['price'] <= max_price
                ]
            else:
                booklist = [
                    b['title'] for b in books
                    if b['price'] <= max_price
                ]

            context = {
                'name': name,
                'category': category,
                'booklist': booklist,
                'max_price': max_price,
            }
            return render(request, 'myapp/results.html', context)
        else:
            return HttpResponse('Invalid data')
    else:
        form = SearchForm()
        return render(request, 'myapp/findbooks.html', {'form': form})


def index(request):
    booklist = Book.objects.all().order_by('id')[:10]

    last_login = request.session.get('last_login')
    if last_login:
        login_message = f"Your last login was at {last_login}"
    else:
        login_message = "Your last login was more than one hour ago"

    context = {
        'booklist': booklist,
        'login_message': login_message,
    }
    return render(request, 'myapp/index.html', context)




    heading1 = '<p>List of available books:</p>'
    response.write(heading1)

    for book in booklist:
        para = f'<p>{book.id}: {book.title}</p>'
        response.write(para)

    # Publishers ordered by descending city name
    publisherlist = Publisher.objects.all().order_by('-city')
    response.write('<br><p>Publishers (sorted by city desc):</p>')
    for pub in publisherlist:
        para = f'<p>{pub.name} — {pub.city}</p>'
        response.write(para)

    return response
def place_order(request):
    from django.template.loader import get_template
    try:
        t = get_template('myapp/placeorder.html')
        print("DEBUG Template Path:", t.origin.name)
    except TemplateDoesNotExist:
        print("DEBUG: Template not found")

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.save()
            form.save_m2m()

            if order.order_type == 1:
                member = order.member
                for b in order.books.all():
                    member.borrowed_books.add(b)

            books = order.books.all()
            return render(request, 'myapp/order_response.html', {
                'order': order,
                'books': books
            })
        else:
            return render(request, 'myapp/placeorder.html', {'form': form})
    else:
        form = OrderForm()
        return render(request, 'myapp/placeorder.html', {'form': form})

