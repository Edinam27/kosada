# Nora's Car Parts Website

A web application for an auto parts e-commerce website built with Flask and Tailwind CSS. This application is designed for the Ghanaian market with Mobile Money and Visa card payment options.

## Features

- Responsive design using Tailwind CSS
- Product browsing by categories
- Product search functionality
- Shopping cart management
- Checkout process with multiple payment options
- Mobile Money integration (MTN, Vodafone, AirtelTigo)
- Visa card payment integration
- User account management

## Project Structure

```
nora_car_parts/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── static/                # Static assets
│   ├── css/               # Tailwind CSS
│   ├── js/                # JavaScript files
│   └── images/            # Website images
├── templates/             # HTML templates
├── models/                # Data models
├── routes/                # Application routes
└── requirements.txt       # Project dependencies
```

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Basic knowledge of Flask and Tailwind CSS

## Installation

1. Clone the repository:

   ```
   git clone <repository-url>
   cd nora-car-parts
   ```

2. Create a virtual environment:

   ```
   python -m venv venv
   ```

3. Activate the virtual environment:

   - On Windows:
     ```
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```
     source venv/bin/activate
     ```

4. Install dependencies:

   ```
   pip install -r requirements.txt
   ```

5. Create a `.env` file with the following content:

   ```
   FLASK_APP=app.py
   FLASK_ENV=development
   SECRET_KEY=your_secret_key
   ```

6. Create the necessary folders for images:

   ```
   mkdir -p static/images
   ```

7. Run the application:

   ```
   flask run
   ```

8. Open your browser and go to `http://127.0.0.1:5000/`

## Payment Integration

### Mobile Money

To enable Mobile Money payments, you'll need to integrate with the appropriate payment gateways:

1. MTN Mobile Money API
2. Vodafone Cash API
3. AirtelTigo Money API

Update the `config.py` file with the appropriate API credentials.

### Visa Card Payments

For Visa card payments, consider integrating with:

1. Paystack
2. Flutterwave
3. ExpressPay

Update the `config.py` file with the appropriate API credentials.

## Customization

### Changing Colors

The website uses a color scheme defined in the templates. To change the colors, update the following:

- Primary color: `#033246`
- Secondary color: `#287393`
- Accent color: `#C23845`

These colors are referenced throughout the templates using Tailwind CSS classes.

### Adding Products

Products are currently stored in a dictionary in `app.py`. In a production environment, you should use a database like SQLite, PostgreSQL, or MongoDB to store product information.

## Deployment

For production deployment, consider the following:

1. Set up a proper database (SQLite, PostgreSQL, MySQL)
2. Configure a web server (Nginx, Apache)
3. Use a WSGI server (Gunicorn, uWSGI)
4. Set up SSL certificates for secure communication
5. Implement proper error handling and logging

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgements

- Flask - Web framework
- Tailwind CSS - CSS framework
- Heroicons - Icons used in the UI
