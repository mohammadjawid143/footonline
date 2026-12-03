# 🍔 FoodOnline — Multi-Vendor Food Marketplace

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2.4-092E20?style=for-the-badge&logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Status](https://img.shields.io/badge/Status-In_Development-orange?style=for-the-badge)

## 📖 Overview

**FoodOnline** is a multi-vendor food marketplace web application built with Django and PostgreSQL, designed to connect restaurants, food vendors, and customers through a centralized platform.

The application provides a foundation for an online food ordering ecosystem, featuring custom user authentication, role-based dashboards, restaurant registration, vendor approval, and dynamic food menu management.

The project follows Django's Model-View-Template (MVT) architecture with modular applications and environment-based configuration.

## ✨ Key Features

### 🔐 Authentication & Authorization

- Custom user model with email-based authentication
- Separate customer and vendor registration
- Role-based access control
- Token-based email verification
- Password recovery and reset
- Session-based authentication
- Role-specific dashboards

### 🏪 Vendor Management

- Restaurant and vendor registration
- Restaurant license upload
- Administrator-controlled vendor approval
- Dedicated vendor dashboard
- Restaurant profile management
- Profile pictures and cover photos
- Address and location data management

### 🍕 Menu Management

- Dynamic menu builder
- Create, update, and delete food categories
- Create, update, and delete food items
- Food images and descriptions
- Price management
- Food availability management
- Automatic slug generation
- Vendor-associated food menus

### 👤 Customer Management

- Customer registration and authentication
- Email account activation
- Dedicated customer dashboard
- Customer profile data
- Password recovery

### ⚙️ Administration

- Django administration panel
- User and vendor management
- Restaurant approval management
- Food category and item management
- Administrative search and filtering

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django 5.2.4 | Web framework |
| PostgreSQL | Relational database |
| HTML5 | Frontend structure |
| CSS3 | Styling |
| JavaScript | Client-side interactions |
| Django ORM | Database operations |
| Django Templates | Server-side rendering |
| Python Decouple | Environment configuration |
| Pillow | Image handling |
| SMTP | Email communication |
| Git & GitHub | Version control |

## 🏗️ System Architecture

The project uses Django's MVT architecture to separate business logic, database models, and presentation.

```text
                Client / Browser
                       |
                       v
                 Django URLs
                       |
                       v
                 Django Views
                       |
          +------------+------------+
          |                         |
          v                         v
    Django Templates          Django ORM
          |                         |
          v                         v
      HTML Response             PostgreSQL
```

## 📂 Project Structure

```text
footonline/
│
├── .github/
│   └── workflows/
│
├── accounts/           # Authentication and user profiles
├── vendor/             # Restaurant and vendor management
├── menu/               # Food categories and items
│
├── foodonline_main/    # Main project configuration
├── templates/          # HTML templates
├── static/             # Static assets
│
├── .env-sample         # Environment configuration sample
├── .gitignore
└── manage.py           # Django management commands
```

### Application Modules

| Module | Responsibility |
|---|---|
| `accounts` | Registration, authentication, user roles and profiles |
| `vendor` | Restaurant registration, profiles and menu operations |
| `menu` | Food categories and food item models |
| `foodonline_main` | Project settings and URL routing |
| `templates` | Application presentation layer |

## 🗄️ Database Design

The main database entities include:

- **User** — authentication, personal information and roles.
- **UserProfile** — profile images, address and location information.
- **Vendor** — restaurant details, license and approval status.
- **Category** — vendor-associated food categories.
- **FoodItem** — food details, images, prices and availability.

### Entity Relationships

```mermaid
erDiagram
    USER ||--o| USER_PROFILE : has
    USER ||--o| VENDOR : owns
    USER_PROFILE ||--o| VENDOR : describes
    VENDOR ||--o{ CATEGORY : manages
    VENDOR ||--o{ FOOD_ITEM : provides
    CATEGORY ||--o{ FOOD_ITEM : contains
```

## 🚀 Getting Started

Follow the instructions below to configure the project for local development.

### Prerequisites

Make sure the following tools are installed:

- Python 3.10 or higher
- PostgreSQL
- pip
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/mohammadjawid143/footonline.git
cd footonline
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

Install the core project dependencies:

```bash
pip install Django==5.2.4 python-decouple Pillow psycopg2-binary
```

### 4. Configure PostgreSQL

Create a PostgreSQL database for the application.

```sql
CREATE DATABASE foodonline;
```

Make sure your PostgreSQL user has the required permissions to access and modify the database.

### 5. Configure Environment Variables

Create a `.env` file in the project root, next to `manage.py`.

```env
SECRET_KEY=your-django-secret-key
DEBUG=True

DB_NAME=foodonline
DB_USER=postgres
DB_PASSWORD=your-database-password
DB_HOST=localhost

EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_HOST_USER=your-email@gmail.com
DJANGO_EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=your-email@gmail.com
```

Use your own database credentials and email provider settings.

For local development without sending real emails, you can use the console email backend:

```env
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

Keep the remaining required email configuration variables defined.

**Important:** Never commit your `.env` file or sensitive credentials to version control.

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Create a Superuser

```bash
python manage.py createsuperuser
```

### 8. Run the Development Server

```bash
python manage.py runserver
```

Open the application in your browser:

- Application: http://127.0.0.1:8000/
- Admin panel: http://127.0.0.1:8000/admin/

## 🔗 Main Application Routes

| Route | Description |
|---|---|
| `/` | Home page |
| `/registerUser/` | Customer registration |
| `/registerVendor/` | Restaurant registration |
| `/login/` | User login |
| `/logout/` | User logout |
| `/myAccount/` | Role-based account redirection |
| `/customerDashboard/` | Customer dashboard |
| `/vendorDashboard/` | Vendor dashboard |
| `/vendor/profile/` | Restaurant profile |
| `/vendor/menu-builer/` | Food menu builder |
| `/forgot_password/` | Password recovery |
| `/admin/` | Administration panel |

## 🔒 Security & Configuration

The application incorporates several Django security mechanisms:

- Password hashing
- CSRF protection
- Authentication middleware
- Role-based view restrictions
- Token-based account activation
- Environment-based credential management

Additional object-level authorization, production configuration, and security testing are recommended before public deployment.

## 🧪 Testing

Run Django's system checks:

```bash
python manage.py check
```

Run the Django test runner:

```bash
python manage.py test
```

## 🗺️ Development Roadmap

### Implemented

- [x] Custom authentication system
- [x] Customer and vendor registration
- [x] Email verification
- [x] Password recovery
- [x] Role-based dashboards
- [x] Restaurant registration and approval data
- [x] Vendor profile management
- [x] Food category management
- [x] Food item management
- [x] PostgreSQL integration

### Proposed Enhancements

- [ ] Public restaurant marketplace
- [ ] Restaurant and food search
- [ ] Location-based restaurant discovery
- [ ] Shopping cart
- [ ] Checkout system
- [ ] Online payment integration
- [ ] Order management
- [ ] Real-time order tracking
- [ ] Restaurant ratings and reviews
- [ ] REST API with Django REST Framework
- [ ] Automated test coverage
- [ ] Docker containerization
- [ ] Production deployment

## 🤝 Contributing

Feedback, suggestions, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Push your branch.
5. Open a pull request.

```bash
git checkout -b feature/new-feature
git add .
git commit -m "Add new feature"
git push origin feature/new-feature
```

## 👨‍💻 Author

**Mohammad Jawid**

- GitHub: [@mohammadjawid143](https://github.com/mohammadjawid143)
- Repository: [FoodOnline](https://github.com/mohammadjawid143/footonline)

## 📄 License

A license has not yet been specified for this repository.

## ⭐ Support

If you find this project useful or interesting, consider giving the repository a star on GitHub.

---

**Built with Python, Django and PostgreSQL.**
