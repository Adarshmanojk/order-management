# Order Management API

A simple Order Management API built using Django and Django REST Framework with role-based authentication (JWT).

## Features

*   **User Management:**
    *   `User` model with `Customer` and `Admin` roles.
    *   Customers can register and log in via API.
    *   Admins can manage customers (though direct API views for customer management are not explicitly implemented per PDF, the `User` model supports it).
*   **Product Management:**
    *   Admins can create, retrieve, update, and delete products.
    *   Customers (and unauthenticated users) can view product listings.
*   **Order Management:**
    *   Customers can place new orders with multiple products (nested order items).
    *   Customers can view only their own orders.
    *   Admins can view, update, and delete all orders.
    *   Automatic calculation of total order amount.
*   **Authentication:** JWT-based authentication using `djangorestframework-simplejwt`.

## Setup Instructions

Follow these steps to get the project up and running locally.

### Prerequisites

*   Python 3.8+
*   pip -r requirements.txt

### Installation

1.  **Navigate to the project directory:**

    ```bash
    cd C:\Users\prana\Downloads\Djn-project
    ```

2.  **Install the required Python packages:**

    ```bash
    pip install django djangorestframework djangorestframework-simplejwt
    ```

3.  **Apply database migrations:**

    ```bash
    python manage.py makemigrations api
    python manage.py migrate
    ```

4.  **Create a superuser (optional, for Django admin interface - not used for API directly):**

    ```bash
    python manage.py createsuperuser
    ```
    Follow the prompts to create your superuser account.

5.  **Run the development server:**

    ```bash
    python manage.py runserver
    ```

    The API will be available at `http://127.0.0.1:8000/api/`.

## API Endpoints and Usage

All API endpoints are prefixed with `/api/`.

### Authentication

#### 1. User Registration (Customer Role)

*   **Endpoint:** `/api/register/`
*   **Method:** `POST`
*   **Body:**
    ```json
    {
        "username": "newcustomer",
        "email": "customer@example.com",
        "password": "password123"
    }
    ```
*   **Note:** By default, registered users are assigned the `customer` role.

#### 2. Obtain JWT Token (Login)

*   **Endpoint:** `/api/token/`
*   **Method:** `POST`
*   **Body:**
    ```json
    {
        "username": "yourusername",
        "password": "yourpassword"
    }
    ```
*   **Response:**
    ```json
    {
        "refresh": "<refresh_token_string>",
        "access": "<access_token_string>"
    }
    ```

#### 3. Refresh JWT Token

*   **Endpoint:** `/api/token/refresh/`
*   **Method:** `POST`
*   **Body:**
    ```json
    {
        "refresh": "<refresh_token_string>"
    }
    ```
*   **Response:**
    ```json
    {
        "access": "<new_access_token_string>"
    }
    ```

### Product Management (Admin Only for CUD)

**Authentication:** Requires `Bearer <access_token>` in `Authorization` header.

#### 1. List All Products & Create Product

*   **Endpoint:** `/api/products/`
*   **Method:** `GET` (Anyone), `POST` (Admin)
*   **Body (for POST):**
    ```json
    {
        "name": "Example Product",
        "description": "A detailed description of the product.",
        "price": "19.99",
        "stock": 100
    }
    ```

#### 2. Retrieve, Update, or Delete Product

*   **Endpoint:** `/api/products/<int:pk>/`
*   **Method:** `GET` (Anyone), `PUT`/`PATCH`/`DELETE` (Admin)
*   **Body (for PUT/PATCH):** (Same as POST for Product, update fields as needed)

### Order Management

**Authentication:** Requires `Bearer <access_token>` in `Authorization` header.

#### 1. List Orders & Create Order

*   **Endpoint:** `/api/orders/`
*   **Method:** `GET` (Customer: own orders; Admin: all orders), `POST` (Customer)
*   **Body (for POST - Customer creates order):**
    ```json
    {
        "items": [
            {
                "product": 1,  # ID of the product
                "quantity": 2
            },
            {
                "product": 3,  # ID of another product
                "quantity": 1
            }
        ]
    }
    ```
*   **Note:** The `total_amount` for the order will be calculated and stored automatically.

#### 2. Retrieve, Update, or Delete Order

*   **Endpoint:** `/api/orders/<int:pk>/`
*   **Method:** `GET` (Customer: own order if accessible; Admin: any order), `PUT`/`PATCH`/`DELETE` (Admin)
*   **Body (for PUT/PATCH - Admin updates order):**
    ```json
    {
        "user": 1, # User ID
        "total_amount": "50.00", # Can be updated, but usually recalculated
        "items": [
            {
                "id": 1, # Existing order_item ID if updating
                "product": 1,
                "quantity": 3
            }
        ]
    }
    ```
    *Note: When updating an order, typically you would update the order items explicitly or re-submit the full list. The `total_amount` is usually recalculated based on items.*
