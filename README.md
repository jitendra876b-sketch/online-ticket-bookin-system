# Online Ticket Booking System

A web-based ticket booking system built with Python and Flask. Users can register, log in, view events, book available seats and check their booking history. Admin users can create events.

## Technologies and Tools

- **Python** – Backend programming
- **Flask** – Web application and REST API
- **HTML** – Registration, login and dashboard pages
- **Mysql** – Database for users, events and bookings
- **JWT** – Login authentication and protected API routes
- **Postman** – API testing

## Features

- User registration and login
- Event listing and available seat display
- Ticket booking
- Booking history
- Admin-only event creation

## How to Run Locally

1. Clone the repository and open the project folder:

   ```bash
   git clone https://github.com/jitendra876b-sketch/online-ticket-bookin-system.git
   cd online-ticket-bookin-system
   ```

2. Install the Python packages:

   ```bash
   pip install flask flask-cors flask-sqlalchemy flask-bcrypt flask-jwt-extended
   ```

3. Start the application:

   ```bash
   python app.py
   ```

4. Open `http://127.0.0.1:5000` in your browser.
