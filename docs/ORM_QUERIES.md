# ORM Queries Documentation

This document describes all complex ORM queries implemented in the Book Review Platform.

## Overview

All complex queries are implemented in `books/queries.py`. These queries use Django's ORM to perform efficient database operations with aggregations, annotations, and optimizations.

## Query 1: Top 3 Books by Average Rating

### Function
```python
get_top_rated_books(limit: int = 3)
```

### Description
Returns the top N books with the highest average rating, including the average rating and total number of reviews for each book.

### Implementation
```python
Book.objects.annotate(
    average_rating=Avg('reviews__rating'),
    review_count=Count('reviews')
).filter(
    review_count__gt=0
).order_by(
    '-average_rating',
    '-review_count'
)[:limit]
```

### Explanation
1. **Annotate**: Adds computed fields to each book:
   - `average_rating`: Calculates the average of all ratings for the book
   - `review_count`: Counts the total number of reviews

2. **Filter**: Only includes books that have at least one review (`review_count__gt=0`)

3. **Order By**: 
   - Primary sort: `-average_rating` (descending, highest first)
   - Secondary sort: `-review_count` (descending, most reviews first)

4. **Limit**: Returns only the top N books (default: 3)

### SQL Equivalent
```sql
SELECT 
    books_book.*,
    AVG(books_review.rating) AS average_rating,
    COUNT(books_review.id) AS review_count
FROM books_book
LEFT JOIN books_review ON books_book.id = books_review.book_id
GROUP BY books_book.id
HAVING COUNT(books_review.id) > 0
ORDER BY average_rating DESC, review_count DESC
LIMIT 3;
```

### Usage Example
```python
from books.queries import get_top_rated_books

top_books = get_top_rated_books(limit=3)
for book in top_books:
    print(f"{book.title}: {book.average_rating:.2f} ({book.review_count} reviews)")
```

### Performance Considerations
- Uses database-level aggregation (efficient)
- Single query with JOIN and GROUP BY
- Index on `reviews.book_id` helps with JOIN performance

---

## Query 2: Users with More Than 5 Reviews

### Function
```python
get_users_with_more_than_n_reviews(min_reviews: int = 5)
```

### Description
Returns all users who have written more than N reviews, including their username (as name), email, and review count.

### Implementation
```python
User.objects.annotate(
    review_count=Count('reviews')
).filter(
    review_count__gt=min_reviews
).order_by(
    '-review_count'
).values(
    'id', 'username', 'email', 'review_count'
)
```

### Explanation
1. **Annotate**: Adds `review_count` field to each user by counting their reviews

2. **Filter**: Only includes users with more than `min_reviews` reviews

3. **Order By**: Sorts by review count descending (most active first)

4. **Values**: Returns only specified fields as dictionaries (more efficient than full objects)

### SQL Equivalent
```sql
SELECT 
    auth_user.id,
    auth_user.username,
    auth_user.email,
    COUNT(books_review.id) AS review_count
FROM auth_user
LEFT JOIN books_review ON auth_user.id = books_review.user_id
GROUP BY auth_user.id, auth_user.username, auth_user.email
HAVING COUNT(books_review.id) > 5
ORDER BY review_count DESC;
```

### Usage Example
```python
from books.queries import get_users_with_more_than_n_reviews

active_users = get_users_with_more_than_n_reviews(min_reviews=5)
for user in active_users:
    print(f"{user['username']}: {user['review_count']} reviews")
```

### Performance Considerations
- Uses `.values()` to return dictionaries instead of full User objects (more efficient)
- Single query with aggregation
- Index on `reviews.user_id` helps with JOIN performance

---

## Query 3: Most Active Reviewer

### Function
```python
get_most_active_reviewer()
```

### Description
Returns the user who has written the most reviews. If multiple users have the same maximum count, returns the first one.

### Implementation
```python
User.objects.annotate(
    review_count=Count('reviews')
).filter(
    review_count__gt=0
).order_by(
    '-review_count'
).first()
```

### Explanation
1. **Annotate**: Adds `review_count` field to each user

2. **Filter**: Only includes users who have written at least one review

3. **Order By**: Sorts by review count descending

4. **First**: Returns the first user (the one with the most reviews)

### SQL Equivalent
```sql
SELECT 
    auth_user.*,
    COUNT(books_review.id) AS review_count
FROM auth_user
LEFT JOIN books_review ON auth_user.id = books_review.user_id
GROUP BY auth_user.id
HAVING COUNT(books_review.id) > 0
ORDER BY review_count DESC
LIMIT 1;
```

### Usage Example
```python
from books.queries import get_most_active_reviewer

reviewer = get_most_active_reviewer()
if reviewer:
    print(f"Most active: {reviewer.username} with {reviewer.review_count} reviews")
```

### Performance Considerations
- Uses `.first()` which translates to `LIMIT 1` in SQL (efficient)
- Single query with aggregation
- Returns `None` if no reviews exist (handled gracefully)

---

## Query 4: Book Reviews with Reviewer Info

### Function
```python
get_book_reviews_with_reviewer_info(book_id: int)
```

### Description
Returns all reviews for a specific book, including reviewer information (username as name and email), sorted by highest rating first.

### Implementation
```python
Review.objects.filter(
    book_id=book_id
).select_related(
    'user',
    'book'
).order_by(
    '-rating',
    '-created_at'
)
```

### Explanation
1. **Filter**: Filters reviews for the specific book

2. **Select Related**: 
   - Optimizes query by performing JOINs for `user` and `book` in a single query
   - Prevents N+1 query problem (without this, each review would trigger separate queries for user and book)

3. **Order By**: 
   - Primary sort: `-rating` (descending, highest rating first)
   - Secondary sort: `-created_at` (descending, most recent first for same rating)

### SQL Equivalent
```sql
SELECT 
    books_review.*,
    auth_user.id AS user_id,
    auth_user.username,
    auth_user.email,
    books_book.id AS book_id,
    books_book.title AS book_title
FROM books_review
INNER JOIN auth_user ON books_review.user_id = auth_user.id
INNER JOIN books_book ON books_review.book_id = books_book.id
WHERE books_review.book_id = %s
ORDER BY books_review.rating DESC, books_review.created_at DESC;
```

### Usage Example
```python
from books.queries import get_book_reviews_with_reviewer_info

reviews = get_book_reviews_with_reviewer_info(book_id=1)
for review in reviews:
    print(f"{review.user.username}: {review.rating} - {review.review_text}")
    # Access user.email without additional query
```

### Performance Considerations
- **Critical**: Uses `select_related()` to avoid N+1 queries
- Without `select_related()`, accessing `review.user` would trigger a separate query for each review
- With `select_related()`, all related data is fetched in a single query
- Composite index on `(book_id, -rating)` optimizes the ORDER BY clause

---

## Helper Query: Book Statistics

### Function
```python
get_book_statistics(book_id: int)
```

### Description
Returns aggregated statistics for a specific book, including average rating and total review count.

### Implementation
```python
book = Book.objects.get(pk=book_id)
reviews = Review.objects.filter(book=book)

return {
    'book': book,
    'average_rating': reviews.aggregate(Avg('rating'))['rating__avg'],
    'review_count': reviews.count()
}
```

### Usage Example
```python
from books.queries import get_book_statistics

stats = get_book_statistics(book_id=1)
print(f"Average rating: {stats['average_rating']}, Reviews: {stats['review_count']}")
```

---

## Performance Best Practices

### 1. Use `select_related()` for Foreign Keys
- Use when accessing related objects via ForeignKey (one-to-one, many-to-one)
- Performs SQL JOIN in a single query
- Example: `Review.objects.select_related('user', 'book')`

### 2. Use `prefetch_related()` for Reverse Foreign Keys
- Use when accessing reverse ForeignKey relationships (one-to-many)
- Performs separate optimized queries
- Example: `Book.objects.prefetch_related('reviews')`

### 3. Use `.values()` or `.values_list()` for Large Datasets
- Returns dictionaries/tuples instead of model instances
- Reduces memory usage
- Faster for read-only operations

### 4. Use Database Indexes
- Indexes are defined in model Meta classes
- Significantly improve query performance
- Especially important for frequently filtered/sorted fields

### 5. Use Aggregations at Database Level
- Use `annotate()` and `aggregate()` instead of Python-level calculations
- Leverages database optimization
- More efficient for large datasets

## Testing Queries

All queries can be tested in Django shell:

```bash
python manage.py shell
```

```python
from books.queries import *
from books.models import Book, Review

# Test top-rated books
top_books = get_top_rated_books(3)
print(list(top_books))

# Test active users
active_users = get_users_with_more_than_n_reviews(5)
print(list(active_users))

# Test most active reviewer
reviewer = get_most_active_reviewer()
print(reviewer)

# Test book reviews
reviews = get_book_reviews_with_reviewer_info(book_id=1)
print(list(reviews))
```
