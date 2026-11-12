
# SmartQ – Intelligent Queue Management and Product Navigation System

## About the Project

SmartQ is a QR-based intelligent queue management and product navigation system designed for supermarkets.

The system aims to reduce customer waiting time at billing counters and make shopping easier by helping customers locate products inside the supermarket.

Customers can scan a QR code, access the system, search for products, join a digital billing queue when they finish shopping, and track their queue status.

## Problem Statement

Customers in supermarkets often experience:
- Long waiting times at billing counters.
- Difficulty identifying the fastest billing counter.
- Difficulty locating products in large supermarkets.
- Lack of real-time information about queue positions and waiting times.

SmartQ aims to address these problems through digital queue management and product navigation.

## Objectives

- Develop a QR-based digital queue management system.
- Generate unique tokens for customers.
- Calculate queue positions and estimated waiting times.
- Recommend suitable billing counters.
- Provide product search and indoor navigation.
- Maintain customer feedback and product requests.
- Demonstrate operating system CPU scheduling algorithms.

## Proposed Features

### 1. Customer Management
- Customer registration and login.
- QR-based system access.
- Customer dashboard.

### 2. Smart Queue Management
- Generate unique digital tokens.
- Display queue position and estimated waiting time.
- Recommend billing counters.
- Support dynamic queue updates.
- Provide "Not Ready Yet" and "I'm Ready" options.

### 3. Product Search and Navigation
- Search for products.
- Display aisle and shelf information.
- Show routes using a sample supermarket map.
- Use graph traversal algorithms for navigation.

### 4. Customer Feedback
- Submit ratings and feedback.
- Request products that customers cannot find.

### 5. OS CPU Scheduling Simulation
- FCFS (First Come First Serve).
- SJF (Shortest Job First).
- Round Robin Scheduling.
- Display Gantt charts and scheduling calculations.

## Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python Flask |
| Database | SQLite |
| Queue Engine | C |
| CPU Scheduling | C |
| Navigation | Graphs and BFS |
| Code Editor | Visual Studio Code |
| Version Control | Git and GitHub |

## Project Structure

SmartQ/
- app.py
- database.py
- requirements.txt
- README.md
- .gitignore
- queue_engine/
- scheduling/
- templates/
- static/
  - css/
  - js/
  - images/
- data/

## Installation and Setup

### Prerequisites
- Python 3
- GCC compiler
- Git
- Visual Studio Code

### Steps

1. Clone the repository:

   git clone https://github.com/psliya46-creator/SmartQ.git

2. Open the project folder:

   cd SmartQ

3. Create a virtual environment:

   python -m venv venv

4. Activate the virtual environment on Windows:

   .\venv\Scripts\Activate.ps1

5. Install dependencies:

   python -m pip install -r requirements.txt

6. Run the application:

   python app.py

7. Open the browser:

   http://127.0.0.1:5000

## Project Status

Initial development and environment setup completed.

Core application features are planned for implementation.

## Team

Developed as a team-based academic project by second-year AIML students.

## Future Scope

- Real-time supermarket deployment.
- Integration with actual billing counters.
- Improved indoor navigation.
- Advanced queue prediction.
- Mobile-friendly customer interface.
