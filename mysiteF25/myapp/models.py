from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone



class Publisher(models.Model):
    name = models.CharField(max_length=200, unique=True, db_index=True)
    website = models.URLField(blank=True)
    city = models.CharField(max_length=80)
    country = models.CharField(max_length=80, default="Canada")

    def __str__(self):
        parts = [self.name]
        if self.city:
            parts.append(self.city)
        if self.country:
            parts.append(self.country)
        return ", ".join(parts)


class Book(models.Model):
    CATEGORY_CHOICES = [
        ("S", "Science&Tech"),
        ("F", "Fiction"),
        ("B", "Biography"),
        ("T", "Travel/Nature"),
    ]
    title = models.CharField(max_length=300, db_index=True)
    category = models.CharField(max_length=1, choices=CATEGORY_CHOICES, db_index=True)
    pages = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, related_name="books")
    description = models.TextField(blank=True, null=True)
    publication_date = models.DateField(null=True, blank=True, db_index=True)

    # ✅ New for Lab 8
    num_reviews = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["title"]
        indexes = [
            models.Index(fields=["title"]),
            models.Index(fields=["category"]),
            models.Index(fields=["publication_date"]),
            models.Index(fields=["publisher", "title"]),
        ]

    def __str__(self):
        return f"{self.title} — {self.publisher.name}"


class Member(User):
    STATUS_CHOICES = [
        (1, 'Regular member'),
        (2, 'Premium member'),
        (3, 'Staff'),
    ]
    status = models.IntegerField(choices=STATUS_CHOICES, default=1)
    address = models.CharField(max_length=300, blank=True)
    city = models.CharField(max_length=80, blank=True)
    province = models.CharField(max_length=30, blank=True)
    last_renewal = models.DateField(default=timezone.now)
    auto_renew = models.BooleanField(default=False)
    borrowed_books = models.ManyToManyField('Book', blank=True, related_name="borrowers")

    class Meta:
        verbose_name = "Member"

    def __str__(self):
        base = f"{self.first_name} {self.last_name}".strip()
        return f"{base} ({self.username})" if self.username else base



class Order(models.Model):
    ORDER_TYPE_CHOICES = [
        (0, 'Purchase'),
        (1, 'Borrow'),
    ]
    books = models.ManyToManyField('Book', related_name="orders")
    member = models.ForeignKey('Member', on_delete=models.CASCADE, related_name="orders")
    order_type = models.IntegerField(choices=ORDER_TYPE_CHOICES, default=1)
    order_date = models.DateField(default=timezone.now)

    def total_items(self):
        return self.books.count()

    def __str__(self):
        label = dict(self.ORDER_TYPE_CHOICES).get(self.order_type, self.order_type)
        return f"Order #{self.pk or 'new'} — {self.member.username} — {label} — {self.order_date}"


# ✅ New model for Lab 8 – Reviews
class Review(models.Model):
    reviewer = models.EmailField()
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField()
    comments = models.TextField(blank=True)
    date = models.DateField(default=timezone.now)

    def __str__(self):
        return f"{self.reviewer} → {self.book.title} (Rating {self.rating})"
