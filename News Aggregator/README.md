# 📰 News Aggregator

A comprehensive Django-based news aggregation platform that collects, processes, and displays news from multiple sources with advanced user personalization features.

## 🚀 Features

### Core Functionality
- **Multi-source News Aggregation**: Integrates with NewsAPI and RSS feeds
- **Real-time Content**: Fetches latest news from various categories
- **Smart Categorization**: Automatic news categorization with emoji icons
- **Advanced Search**: Full-text search across titles, content, and summaries
- **Responsive Design**: Mobile-first approach with Bootstrap 5

### User Features
- **User Authentication**: Registration, login, and profile management
- **Personalized Feed**: AI-ready recommendation system based on reading history
- **Save Articles**: Bookmark articles for later reading
- **Comment System**: Threaded comments with reply functionality
- **Reading History**: Track user engagement and preferences
- **Dark Mode**: Toggle between light and dark themes
- **User Dashboard**: Personal statistics and quick actions

### Technical Features
- **RESTful API**: AJAX endpoints for dynamic interactions
- **Database Optimization**: Indexed queries and efficient relationships
- **Management Commands**: Automated news fetching and data seeding
- **Admin Panel**: Django admin with custom configurations
- **Static File Management**: Organized CSS, JS, and image assets

## 🛠️ Technology Stack

- **Backend**: Django 2.2.7
- **Database**: SQLite (development) / PostgreSQL ready
- **Frontend**: HTML5, CSS3, JavaScript (ES6)
- **Styling**: Bootstrap 5.1.3, Custom CSS with CSS Variables
- **APIs**: NewsAPI, RSS feeds
- **Tools**: Python 3.12, Git

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/gamaboko-kampachiro/News-Aggregator.git
   cd News-Aggregator
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   - Get your free API key from [NewsAPI](https://newsapi.org/)
   - Update `newsaggregator/settings.py` with your API key

5. **Set up database**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Load initial data**
   ```bash
   python manage.py load_initial_data
   python manage.py fetch_news
   ```

7. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

8. **Run the server**
   ```bash
   python manage.py runserver
   ```

Visit `http://127.0.0.1:8000` to view the application.

## 🏗️ Project Structure

```
News-Aggregator/
├── newsaggregator/          # Main Django project
├── news/                    # Core news functionality
├── users/                   # User management
├── templates/               # HTML templates
├── static/                  # Static files (CSS, JS, images)
├── requirements.txt         # Python dependencies
└── manage.py               # Django management script
```

## 🔧 Configuration

### NewsAPI Setup
1. Sign up at [NewsAPI](https://newsapi.org/)
2. Get your free API key
3. Update `NEWS_API_KEY` in `settings.py`

### RSS Feeds
The system supports multiple RSS feeds. Add more in `news/utils.py`:
```python
rss_feeds = [
    {'name': 'Source Name', 'url': 'RSS_URL', 'category': 'Category'},
    # Add more feeds here
]
```

## 📱 Usage

### For Visitors
- Browse latest news articles
- Search and filter by categories
- Read full articles with related content
- Subscribe to newsletter

### For Registered Users
- Save articles for later reading
- Create personalized news feed
- Comment on articles
- Track reading history
- Customize preferences
- Access user dashboard

### For Administrators
- Access Django admin panel at `/admin/`
- Manage users, articles, and categories
- Moderate comments
- Trigger manual news refresh

## 🎨 Customization

### Adding New Categories
1. Go to Django admin panel
2. Add new category with name, slug, and emoji icon
3. The system will automatically categorize matching articles

### Styling
- **Main styles**: `static/css/main.css`
- **Dark mode**: `static/css/dark-mode.css`
- **Responsive**: `static/css/responsive.css`

### Adding News Sources
1. Update `news/utils.py`
2. Add new RSS feeds or API integrations
3. Run `python manage.py fetch_news` to test

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [NewsAPI](https://newsapi.org/) for providing free news data
- [Bootstrap](https://getbootstrap.com/) for the responsive framework
- [Django](https://www.djangoproject.com/) for the robust web framework
- All RSS feed providers for open content access

## 📧 Contact

**Developer**: gamaboko-kampachiro  
**GitHub**: [https://github.com/gamaboko-kampachiro](https://github.com/gamaboko-kampachiro)

---

⭐ If you found this project helpful, please give it a star on GitHub!