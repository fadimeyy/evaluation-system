# Team Presentation Evaluation System

A comprehensive web-based evaluation system for team presentations, built with Python and FastAPI. This system combines student peer evaluations (40%) and teacher assessments (60%) using a multi-criteria scoring approach to calculate fair and objective final grades.

## 🎯 Features

- **Multi-Criteria Evaluation**: 6 customizable evaluation criteria with adjustable weights
- **Dual Evaluation System**: Combines student votes (40%) and teacher scores (60%)
- **Dynamic Criteria Management**: Add, update, and customize evaluation criteria on the fly
- **Student Authentication**: Secure student login using student numbers
- **Team Management**: Support for multiple classrooms, teams, and students
- **Voting Controls**: Prevents self-voting and duplicate votes
- **Automatic Calculation**: Real-time weighted score calculation
- **RESTful API**: Clean API endpoints for all operations
- **Data Integrity**: Built-in validation for scores, weights, and business rules

## 🏗️ Architecture

The project follows Object-Oriented Programming (OOP) principles and layered architecture:

### Core Models
- **Classroom**: Manages classroom information
- **Team**: Handles team data and relationships
- **Student**: Stores student information with authentication
- **Vote**: Records both student and teacher evaluations (JSON format)
- **Criteria**: Defines evaluation criteria and weights
- **EvaluationConfig**: Manages student/teacher weight configuration

### Design Principles Applied
- **Encapsulation**: Each class manages its own data and behavior
- **Inheritance**: All models inherit from SQLAlchemy Base
- **Abstraction**: Complex calculations abstracted in EvaluationService
- **Polymorphism**: Vote class handles both student and teacher scores

## 🛠️ Technology Stack

- **Backend**: Python 3.10+
- **Web Framework**: FastAPI
- **ORM**: SQLAlchemy
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript
- **API**: RESTful API with automatic documentation

## 📦 Installation

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/fadimeyy/evaluation-system.git
cd evaluation-system
```

2. **Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install fastapi uvicorn sqlalchemy
```

4. **Run the application**
```bash
uvicorn main:app --reload
```

5. **Access the application**
- Main interface: http://127.0.0.1:8000
- Admin panel: http://127.0.0.1:8000/?admin=1
- API documentation: http://127.0.0.1:8000/docs

## 🚀 Quick Start

### 1. Populate Database (Optional)

Use the provided script to create sample data (1 classroom, 8 teams, 40 students):

```bash
python populate_db.py
```

This creates:
- 1 Classroom: "Yazılım Mühendisliği 2024"
- 8 Teams: Ekip A through Ekip H
- 40 Students: 5 students per team with random Turkish names

### 2. Student Voting Simulation (Optional)

Automatically generate votes from all students:

```bash
python auto_vote.py
```

This simulates:
- Each student votes for all other teams (7 teams)
- Random scores between 75-95 for each criterion
- Total of 280 votes (40 students × 7 teams)

### 3. Manual Usage

**Create a Classroom:**
```bash
curl -X POST "http://127.0.0.1:8000/create-classroom?name=Software%20Engineering%202024"
```

**Create a Team:**
```bash
curl -X POST "http://127.0.0.1:8000/create-team?name=Team%20A&classroom_id=1"
```

**Create a Student:**
```bash
curl -X POST "http://127.0.0.1:8000/create-student?name=John%20Doe&student_number=2021123456&team_id=1"
```

**Student Login:**
```bash
curl "http://127.0.0.1:8000/student-login/2021123456"
```

**Submit Student Vote:**
```bash
curl -X POST "http://127.0.0.1:8000/vote-detailed-student?student_id=1&target_team_id=2&scores={\"1\":85,\"2\":90,\"3\":80,\"4\":88,\"5\":92,\"6\":87}"
```

**Submit Teacher Score:**
```bash
curl -X POST "http://127.0.0.1:8000/teacher-score-detailed?team_id=1&scores={\"1\":88,\"2\":92,\"3\":85,\"4\":90,\"5\":94,\"6\":89}"
```

**Calculate Final Score:**
```bash
curl "http://127.0.0.1:8000/calculate-team-score-detailed/1"
```

## 📊 Default Evaluation Criteria

| Criterion | Weight | Description |
|-----------|--------|-------------|
| Subject Mastery | 15% | Knowledge of the topic |
| Presentation | 15% | Communication skills |
| Appearance | 5% | Professional appearance |
| Team Coordination | 10% | Teamwork and task distribution |
| Visual Quality | 35% | Slides and visual materials |
| General Impression | 20% | Overall impression |

**Total Weight**: 100%

## 🔌 API Endpoints

### Classroom & Team Management
- `POST /create-classroom` - Create a new classroom
- `POST /create-team` - Create a new team

### Student Management
- `POST /create-student` - Register a new student
- `GET /student-login/{student_number}` - Student authentication
- `GET /students-by-team/{team_id}` - List students in a team
- `GET /all-students` - List all students

### Criteria Management
- `GET /criteria` - Get all criteria
- `POST /criteria` - Add new criterion
- `PUT /criteria/{criteria_id}` - Update criterion

### Voting System
- `POST /vote-detailed-student` - Submit student vote
- `POST /teacher-score-detailed` - Submit teacher score

### Calculation
- `GET /calculate-team-score-detailed/{team_id}` - Calculate final score

### Configuration
- `GET /config` - Get evaluation weights
- `PUT /config` - Update student/teacher weights

## 🗄️ Database Schema

```
Classroom (1) ─── (N) Team (1) ─── (N) Student
                        │
                        │
                     Vote (N) ─── Criteria (N)
                        
EvaluationConfig (singleton)
```

### Vote Data Structure
Votes are stored in JSON format:
```json
{
  "1": 85,  // Criteria ID: Score
  "2": 90,
  "3": 80,
  "4": 88,
  "5": 92,
  "6": 87
}
```

## ⚙️ Business Rules

1. **Voting Restrictions**:
   - Students cannot vote for their own team
   - Each student can vote once per team
   - Maximum 5 votes per team (one per team member)

2. **Score Validation**:
   - All scores must be between 0-100
   - All criteria must be scored
   - Criteria weights must sum to 1.0 (100%)

3. **Weight Configuration**:
   - Student weight + Teacher weight = 1.0
   - Default: 40% student, 60% teacher

4. **Final Score Calculation**:
```
For each criterion:
  weighted_score = (student_avg × student_weight) + (teacher_score × teacher_weight)

Final Score = Σ(weighted_score × criterion_weight)
```

## 📱 User Interface

The system provides two interfaces:

1. **Student Interface**:
   - Login with student number
   - View available teams
   - Submit votes for other teams
   - View criteria and weights

2. **Admin Interface** (`?admin=1`):
   - Manage classrooms, teams, students
   - Configure criteria and weights
   - Submit teacher scores
   - View final calculations

## 🧪 Testing

The project includes automated scripts for testing:

- `populate_db.py`: Creates sample data structure
- `auto_vote.py`: Simulates student voting process

## 📈 Calculation Example

**Example Team Score Calculation:**

Given:
- 5 students voted for Team A
- Student average for "Subject Mastery" (15% weight): 87
- Teacher score for "Subject Mastery": 92
- Configuration: 40% student, 60% teacher

Calculation:
```
Weighted Score = (87 × 0.4) + (92 × 0.6) = 90.0
Criterion Contribution = 90.0 × 0.15 = 13.5 points
```

Repeat for all criteria, sum for final score.
