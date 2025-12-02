<<<<<<< HEAD
# Soul Sukoon - Mental Wellness Application

A Flask-based web application designed to support mental wellness through journaling, mood tracking, and emotional support.

## 🌟 Features

- **User Authentication**: Secure login and registration system
- **Journal Entries**: Create and manage personal journal entries with mood tags
- **Mood Tracking**: Track your emotional state over time
- **Emotion Recognition**: Analyze facial emotions
- **Mindfulness Games**: Interactive games for relaxation and stress relief
- **Personalized Recommendations**: Get tailored suggestions based on your mood and preferences
- **Mandala Drawing**: Creative mindfulness activity

## 🚀 Getting Started

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository** (or download the files)
   ```bash
   git clone https://github.com/YOUR_USERNAME/soul-sukoon-website.git
   cd soul-sukoon-website
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   - Create a `.env` file in the root directory
   - Add your secret key:
     ```
     SECRET_KEY=your-secret-key-here
     ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Open in browser**
   - Visit `http://localhost:5000`

## 📁 Project Structure

```
soul-sukoon-website/
├── app.py                 # Main Flask application
├── requirements.txt       # Project dependencies
├── templates/             # HTML templates
│   ├── base.html         # Base template
│   ├── home.html         # Home page
│   ├── login.html        # Login page
│   ├── register.html     # Registration page
│   ├── dashboard.html    # User dashboard
│   ├── journal.html      # Journal entries page
│   ├── emotions.html     # Emotion tracking
│   ├── games.html        # Games page
│   ├── mandala.html      # Mandala drawing
│   └── recommendations.html # Recommendations
├── static/               # Static files
│   ├── css/
│   │   └── style.css    # Stylesheet
│   ├── js/
│   │   ├── games.js     # Game scripts
│   │   └── recommendations.js
│   └── images/          # Images
├── migrations/           # Database migrations
└── .gitignore           # Git ignore rules
```

## 🛠 Technologies Used

- **Backend**: Flask, Flask-SQLAlchemy, Flask-Login, Flask-Migrate
- **Database**: SQLite
- **Frontend**: HTML, CSS, JavaScript
- **Security**: Werkzeug (password hashing)
- **Utilities**: python-dotenv, pytz

## 📝 Environment Variables

Create a `.env` file with:
```
SECRET_KEY=your-secure-random-key
```

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.

## 📄 License

This project is open source and available under the MIT License.

## 💬 Support

For questions or issues, please open a GitHub issue.

---

**Made with ❤️ for mental wellness**
=======
# Soul_Sukoon
A web interface for Mood enhancing.
>>>>>>> 27106811d87835b5fcce4ff3a5c0311672665906
