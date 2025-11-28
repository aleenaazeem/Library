from django import forms
from myapp.models import Order, Review, Book
class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['books', 'member', 'order_type']
        widgets = {
            'books': forms.CheckboxSelectMultiple(),
            'order_type': forms.RadioSelect
        }
        labels = {
            'member': 'Member name',
        }
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['reviewer', 'book', 'rating', 'comments']
        widgets = {
            'book': forms.RadioSelect,
        }
        labels = {
            'reviewer': 'Please enter a valid email',
            'rating': 'Rating: An integer between 1 (worst) and 5 (best)',
        }

class FeedbackForm(forms.Form):
    FEEDBACK_CHOICES = [
        ('B', 'Borrow'),
        ('P', 'Purchase'),
    ]
    feedback = forms.MultipleChoiceField(
    choices=FEEDBACK_CHOICES,
    label='Would you like to:',
    widget=forms.CheckboxSelectMultiple
)



class SearchForm(forms.Form):
    name = forms.CharField(
        label='Your Name',
        max_length=50,
        required=False
    )

    CATEGORY_CHOICES = [
        ('fiction', 'Fiction'),
        ('science', 'Science'),
        ('technology', 'Technology'),
        ('history', 'History'),
    ]

    category = forms.ChoiceField(
        choices=CATEGORY_CHOICES,
        widget=forms.RadioSelect,
        required=False,
        label='Select a category:'
    )

    max_price = forms.IntegerField(
        label='Maximum Price',
        min_value=0,
        required=True
    )
