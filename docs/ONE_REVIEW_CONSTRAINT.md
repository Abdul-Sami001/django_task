# One Review Per User Per Book - Constraint Mechanism

## Overview

The Book Review Platform enforces a critical business rule: **Each user can only review a book once**. This constraint is implemented at multiple levels to ensure data integrity and provide clear error messages.

## Implementation Layers

### 1. Database Level (Primary Enforcement)

**Location**: `books/models.py` - Review model Meta class

```python
class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reviews')
    # ... other fields ...
    
    class Meta:
        # Unique constraint: A user can only review a book once
        unique_together = [['user', 'book']]
```

**How it works**:
- Django creates a **UNIQUE constraint** in the database on the combination of `(user_id, book_id)`
- This is enforced at the **database level**, meaning even if application logic fails, the database will reject duplicate reviews
- The constraint is created when migrations are run: `python manage.py migrate`

**Database Schema**:
```sql
CREATE UNIQUE INDEX books_review_user_id_book_id_unique 
ON books_review (user_id, book_id);
```

**Benefits**:
- **Data Integrity**: Impossible to have duplicate reviews even with concurrent requests
- **Performance**: Database-level constraint is faster than application-level checks
- **Reliability**: Works even if application code has bugs

### 2. Application Level (User-Friendly Error Messages)

**Location**: `books/serializers.py` - ReviewSerializer.create() method

```python
def create(self, validated_data):
    user = self.context['request'].user
    book = validated_data['book']
    
    # Check if user has already reviewed this book
    if Review.objects.filter(user=user, book=book).exists():
        raise serializers.ValidationError(
            {"book": "You have already reviewed this book. Each user can only review a book once."}
        )
    
    validated_data['user'] = user
    return super().create(validated_data)
```

**How it works**:
- Before creating a review, the serializer checks if a review already exists
- If found, raises a **ValidationError** with a clear, user-friendly message
- This happens **before** the database constraint is checked

**Benefits**:
- **Better UX**: Users get clear error messages instead of database errors
- **Early Detection**: Catches duplicates before attempting database insert
- **API-Friendly**: Returns proper HTTP 400 status with JSON error response

### 3. View Level (Additional Safety)

**Location**: `books/views.py` - ReviewViewSet.create() method

```python
def create(self, request, book_id=None):
    # ... validation code ...
    
    # Check if user has already reviewed this book
    book_id = serializer.validated_data['book'].id
    if Review.objects.filter(user=request.user, book_id=book_id).exists():
        return Response(
            {"error": "You have already reviewed this book. Each user can only review a book once."},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    serializer.save(user=request.user)
    # ...
```

**How it works**:
- The view performs an additional check before saving
- Provides an extra layer of validation
- Ensures the user from the JWT token is used (not from request data)

## Constraint Flow Diagram

```
User Request
    ↓
View Layer (ReviewViewSet.create)
    ↓
Serializer Layer (ReviewSerializer.create)
    ↓ Check: Does review exist?
    ├─ Yes → Return 400 Error (User-friendly message)
    └─ No → Continue
        ↓
Database Insert Attempt
    ↓
Database Constraint Check
    ├─ Violation → Database Error (IntegrityError)
    └─ Success → Review Created
```

## Error Handling

### Scenario 1: User tries to review same book twice

**Request**:
```bash
POST /api/reviews/
Authorization: Bearer <token>
{
  "book": 1,
  "rating": 5,
  "review_text": "Great book!"
}
```

**First Request** (Success):
- Status: 201 Created
- Review is created successfully

**Second Request** (Error):
- Status: 400 Bad Request
- Response:
```json
{
  "book": "You have already reviewed this book. Each user can only review a book once."
}
```

### Scenario 2: Concurrent Requests (Race Condition)

Even if two requests arrive simultaneously:
1. Both pass application-level checks
2. First request creates review successfully
3. Second request hits database constraint
4. Database returns IntegrityError
5. Django converts to 400 Bad Request

## Testing the Constraint

### Test Case 1: Normal Flow
```python
from django.contrib.auth.models import User
from books.models import Book, Review

user = User.objects.get(username='john_doe')
book = Book.objects.get(id=1)

# First review - should succeed
review1 = Review.objects.create(user=user, book=book, rating=5)
print("First review created successfully")

# Second review - should fail
try:
    review2 = Review.objects.create(user=user, book=book, rating=4)
except IntegrityError:
    print("Constraint enforced: Cannot create duplicate review")
```

### Test Case 2: API Test
```bash
# Create first review
curl -X POST http://127.0.0.1:8000/api/reviews/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"book": 1, "rating": 5}'

# Try to create second review (should fail)
curl -X POST http://127.0.0.1:8000/api/reviews/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"book": 1, "rating": 4}'
# Returns: {"book": "You have already reviewed this book..."}
```

## Migration Details

The unique constraint is created in the migration file:

```python
# books/migrations/0001_initial.py
class Migration(migrations.Migration):
    operations = [
        migrations.CreateModel(
            name='Review',
            # ...
            options={
                'unique_together': {('user', 'book')},
            },
        ),
    ]
```

When you run `python manage.py migrate`, Django creates:
- The `books_review` table
- A unique index on `(user_id, book_id)`

## Why Multiple Layers?

1. **Database Level**: Ultimate protection, works even with direct database access
2. **Serializer Level**: Provides user-friendly error messages
3. **View Level**: Additional validation and security checks

This **defense-in-depth** approach ensures:
- Data integrity at all levels
- Better user experience with clear error messages
- Protection against race conditions
- Security against malicious requests

## Summary

The "one review per user per book" constraint is enforced through:

1. ✅ **Database UNIQUE constraint** - Primary enforcement
2. ✅ **Serializer validation** - User-friendly errors
3. ✅ **View validation** - Additional safety

This multi-layered approach ensures data integrity while providing excellent user experience.
