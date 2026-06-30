# Django REST Framework E-Commerce API

A clean, modular, and highly scalable RESTful API for an e-commerce platform built with Django and Django REST Framework (DRF). This project follows software engineering best practices, emphasizing modular application design, robust data validation, and strict permission controls.

## Project Structure

The project is structured with a dedicated apps directory to maintain clean and decoupled application domains:

store/
├── apps/

│   ├── accounts/    # Custom user model & authentication (JWT)

│   ├── carts/       # Cart management and cart items logic

│   ├── products/    # Product catalog and dynamic categories

│   ├── orders/      # Invoice snapshots, order transitions & status management

│   ├── dicounts/     # Advanced business constraint coupon validations

│   ├── reviews/     # Product rating system with strict ownership permissions

│   └── payments/    # Gateway financial transaction logging & secure callbacks

├── store/           # Project configuration directory (settings.py, urls.py)

└── manage.py

## Features

- Custom Accounts: Secure token-based authentication using rest_framework_simplejwt.
- Dynamic Store & Ratings: Product catalog featuring dynamic queries that calculate average_rating (optimized using database-level Avg aggregation) and approved reviews_count.
- Cart & Order System: Seamless cart-to-order transitions. Captures an absolute snapshot of the total pricing, shipping costs, and calculated discount deductions.
- Advanced Coupon Logic: Evaluates 6 distinct commercial constraints (activation states, validity ranges, platform-wide usage ceilings, per-user limits, and minimum order requirements).
- Secure Reviews: Product rating and feedback mechanism restricted via custom object-level permissions (IsReviewOwnerOrReadOnly), allowing only authors or staff to edit/delete.
- Financial Payments: Tracks banking transactions via unique transaction_uuid tokens. Prevents data cascading using models.PROTECT and securely processes sandbox ZarinPal callback reconciliations.

## Technology Stack

- Framework: Django 5.x & Django REST Framework (DRF)
- Authentication: JWT (JSON Web Tokens) via SimpleJWT
- Database: PostgreSQL (Production) / SQLite (Development)
- Text Editor: Django CKEditor 5
- Environment Management: Python-dotenv

## Installation & Setup

Follow these steps to set up and run the project locally:

1. Clone the Repository
git clone https://github.com/yourusername/your-repo-name.git
cd your-repo-name

2. Set Up a Virtual Environment
Windows:
python -m venv env
.\env\Scripts\activate

macOS/Linux:
python3 -m venv env
source env/bin/activate

3. Install Dependencies
pip install -r requirements.txt

4. Configure Environment Variables
Create a .env file in the root directory (alongside manage.py) based on the .env.example file:
DEBUG=True
SECRET_KEY=your-super-secret-django-key

5. Apply Migrations & Run Server
python manage.py makemigrations
python manage.py migrate
python manage.py runserver

The API will now be accessible at http://127.0.0.1:8000/

## API Endpoints (Core Workflow)

- Store (GET): /api/v1/store/ -> Lists all products with average ratings
- Discounts (POST): /api/v1/coupons/apply/ -> Validates and applies a coupon to a pending order
- Reviews (POST): /api/v1/reviews/product-reviews/ -> Submits a product review (Auth Required)
- Reviews (PATCH/DELETE): /api/v1/reviews/product-reviews/id/ -> Modifies/removes a review (Owner Only)
- Payments (POST): /api/v1/payments/initiate/ -> Registers transaction and requests gateway token
- Payments (GET): /api/v1/payments/callback/uuid/ -> Handles bank gateway callback verification

## License
This project is licensed under the MIT License - see the LICENSE file for details.
