# AI Study Planner Application

A comprehensive web-based study planning application built with Python Flask that helps students organize their studies, track progress, and optimize their learning schedule using AI-powered timetable generation.

## Features

### Core Features
- ✅ **User Authentication**: Secure registration and login system
- ✅ **Dashboard**: Daily, weekly, and monthly views of study plans
- ✅ **Subject Management**: Create and manage subjects with custom colors
- ✅ **Topic Management**: Add topics with deadlines, priorities, and descriptions
- ✅ **AI Timetable Generator**: Smart algorithm that creates optimal study schedules based on:
  - Available hours per day
  - Subject priorities
  - Topic deadlines
  - User preferences
- ✅ **Progress Tracking**: 
  - Completion percentage per subject
  - Study time logging
  - Visual progress indicators
- ✅ **Visual Charts**: 
  - Subject-wise study time (bar charts)
  - Weekly study time distribution
  - Monthly study time breakdown (doughnut charts)
  - Study time timeline (line charts)
- ✅ **Reminder Notifications**: 
  - Upcoming deadline reminders (7 days ahead)
  - Overdue topic alerts
  - Real-time notification badge
- ✅ **Dark/Light Mode**: Toggle between themes with persistent storage
- ✅ **PDF Export**: Export complete study plan as PDF document
- ✅ **Responsive Design**: Works seamlessly on mobile and desktop devices

## Tech Stack

### Backend
- **Flask 3.0.0**: Web framework
- **Flask-Login**: User session management
- **Flask-SQLAlchemy**: Database ORM
- **SQLite**: Database (easily upgradeable to PostgreSQL)
- **bcrypt**: Password hashing
- **ReportLab**: PDF generation
- **NumPy**: Data processing for AI algorithms

### Frontend
- **Jinja2 Templates**: Server-side rendering
- **Vanilla JavaScript**: Interactive functionality
- **Chart.js**: Data visualization
- **CSS3**: Modern styling with CSS variables for theming

## Project Structure

```
AI Study Planner application/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── models.py            # Database models
│   ├── routes/              # Route blueprints
│   │   ├── auth.py          # Authentication routes
│   │   ├── dashboard.py     # Dashboard routes
│   │   ├── subjects.py      # Subject/topic management
│   │   ├── timetable.py     # Timetable routes
│   │   ├── progress.py      # Progress tracking
│   │   ├── export.py        # PDF export
│   │   └── notifications.py # Reminder system
│   ├── templates/           # HTML templates
│   │   ├── base.html        # Base template
│   │   ├── auth/           # Auth pages
│   │   ├── dashboard/      # Dashboard pages
│   │   ├── subjects/       # Subject pages
│   │   ├── timetable/      # Timetable pages
│   │   └── progress/      # Progress pages
│   ├── static/             # Static files
│   │   ├── css/           # Stylesheets
│   │   └── js/            # JavaScript files
│   └── utils/             # Utility modules
│       └── ai_timetable.py # AI timetable generator
├── instance/              # Database files
├── requirements.txt        # Python dependencies
├── run.py                 # Application entry point
└── README.md             # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone/Navigate to Project
```bash
cd "/Users/ruchita/Downloads/Without_MCP/AI Study Planner application"
```

### Step 2: Create Virtual Environment (Recommended)
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application
```bash
python run.py
```

The application will be available at `http://localhost:5000`

## Usage Guide

### Getting Started

1. **Register an Account**
   - Click "Sign Up" on the login page
   - Enter username, email, and password
   - Create your account

2. **Create Subjects**
   - Navigate to "Subjects" from the main menu
   - Click "+ Add Subject"
   - Enter subject name and choose a color
   - Click "Add Subject"

3. **Add Topics**
   - Click on a subject card
   - Click "+ Add Topic"
   - Fill in topic details:
     - Topic name (required)
     - Description (optional)
     - Deadline (optional)
     - Priority (Low/Medium/High)
   - Save the topic

4. **Generate AI Timetable**
   - Go to "Timetable" page
   - Click "🤖 Generate AI Timetable"
   - Set your available hours for each day
   - Configure session and break durations
   - Click "Generate Timetable"
   - The AI will create an optimal schedule based on:
     - Your subjects and topics
     - Deadlines and priorities
     - Available time slots

5. **Track Progress**
   - Log study sessions in the "Progress" page
   - View completion percentages
   - See visual charts of your study time
   - Monitor your learning journey

6. **View Reminders**
   - Click the bell icon (🔔) in the navbar
   - See upcoming deadlines and overdue topics
   - Get notified about important dates

7. **Export Study Plan**
   - Go to "Progress" page
   - Click "📄 Export PDF"
   - Download your complete study plan

### Features in Detail

#### AI Timetable Generator
The AI algorithm considers:
- **Priority Scoring**: High-priority topics get more time slots
- **Deadline Proximity**: Topics with closer deadlines are scheduled earlier
- **Subject Distribution**: Ensures balanced study time across subjects
- **Time Optimization**: Fits sessions into your available hours

#### Progress Tracking
- **Completion Percentage**: Automatically calculated based on completed topics
- **Study Time Logging**: Record actual study sessions
- **Visual Analytics**: Charts show patterns and trends
- **Timeline View**: See your study activity over time

#### Reminder System
- **7-Day Lookahead**: Notifications for deadlines within 7 days
- **Overdue Alerts**: Immediate notifications for missed deadlines
- **Priority-Based**: High-priority topics get highlighted
- **Real-Time Updates**: Badge shows count of active reminders

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `GET /auth/logout` - Logout user

### Dashboard
- `GET /` - Main dashboard
- `GET /api/daily?date=YYYY-MM-DD` - Get daily data
- `GET /api/weekly?start_date=YYYY-MM-DD` - Get weekly data
- `GET /api/monthly?year=YYYY&month=MM` - Get monthly data
- `POST /api/user/theme` - Update user theme

### Subjects
- `GET /subjects` - List all subjects
- `GET /subjects/api/all` - Get subjects (JSON)
- `POST /subjects/create` - Create subject
- `GET /subjects/<id>` - Subject detail page
- `PUT /subjects/<id>/update` - Update subject
- `DELETE /subjects/<id>/delete` - Delete subject

### Topics
- `POST /subjects/<id>/topics` - Create topic
- `PUT /subjects/topics/<id>/update` - Update topic
- `DELETE /subjects/topics/<id>/delete` - Delete topic

### Timetable
- `GET /timetable` - Timetable page
- `GET /timetable/api/get` - Get current timetable
- `POST /timetable/api/generate` - Generate AI timetable
- `POST /timetable/api/save` - Save timetable
- `DELETE /timetable/api/delete/<id>` - Delete timetable entry

### Progress
- `GET /progress` - Progress page
- `GET /progress/api/overview` - Get progress overview
- `GET /progress/api/subject-wise` - Get subject-wise data
- `GET /progress/api/timeline` - Get timeline data
- `POST /progress/api/sessions` - Log study session

### Export
- `GET /export/pdf` - Export study plan as PDF

### Notifications
- `GET /notifications/api/reminders` - Get reminder notifications

## Configuration

### Environment Variables (Optional)
Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///study_planner.db
```

### Database
The application uses SQLite by default. To use PostgreSQL:

1. Install PostgreSQL adapter: `pip install psycopg2-binary`
2. Update `DATABASE_URL` in `.env`:
   ```
   DATABASE_URL=postgresql://user:password@localhost/study_planner
   ```

## Customization

### Adding Custom Colors
Edit subject colors in the subject creation form or update them in the database.

### Modifying AI Algorithm
Edit `app/utils/ai_timetable.py` to customize the timetable generation logic.

### Styling
Modify `app/static/css/main.css` to customize the appearance. The theme system uses CSS variables for easy customization.

## Troubleshooting

### Database Issues
If you encounter database errors:
```bash
# Delete the database and recreate
rm instance/study_planner.db
python run.py  # Tables will be created automatically
```

### Port Already in Use
Change the port in `run.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Missing Dependencies
```bash
pip install -r requirements.txt --upgrade
```

## Future Enhancements

Potential features for future versions:
- [ ] Calendar integration (Google Calendar, iCal)
- [ ] Mobile app (React Native)
- [ ] Study group collaboration
- [ ] Pomodoro timer integration
- [ ] Study streak tracking
- [ ] Achievement badges
- [ ] Study notes and flashcards
- [ ] Integration with learning platforms
- [ ] Advanced analytics and insights
- [ ] Email notifications

## License

This project is open source and available for educational purposes.

## Support

For issues or questions:
1. Check the code comments
2. Review the API documentation
3. Check browser console for JavaScript errors
4. Review Flask logs for backend errors

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

---

**Happy Studying! 📚✨**
