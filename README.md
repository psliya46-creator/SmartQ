# SmartQ - Intelligent Queue Management and Product Navigation System

## 1. About the Project

SmartQ is a QR-based supermarket queue management and product navigation system developed to improve the shopping experience.

The system helps customers search for products, locate products using a predefined supermarket map, join a digital billing queue, and track their queue status.

SmartQ combines web development, database management, C programming, operating system scheduling algorithms, and graph traversal techniques.

## 2. Problem Statement

Supermarket customers may face:
- Long waiting times at billing counters.
- Difficulty identifying suitable billing counters.
- Difficulty locating products inside large supermarkets.
- Lack of information about queue positions and estimated waiting times.

SmartQ addresses these challenges through digital queue management and product navigation.

## 3. Objectives

- Develop a QR-based digital queue management system.
- Generate unique queue tokens for customers.
- Calculate queue positions and estimated waiting times.
- Recommend suitable billing counters.
- Implement a C-based linked-list queue.
- Demonstrate CPU scheduling algorithms.
- Provide product search and graph-based navigation.
- Collect customer feedback and product requests.

## 4. Implemented Features

### 4.1 Customer Management
- Customer registration and login.
- Customer dashboard.
- Individual queue-token tracking.

### 4.2 Smart Queue Management
- Unique digital token generation.
- Dynamic queue updates.
- Queue position and estimated waiting-time display.
- Counter assignment and recommendation.
- Customer readiness management.
- Queue cancellation.
- Checkout start and completion.

### 4.3 C-Based Linked-List Queue
- Queue implemented using C.
- Enqueue and dequeue operations.
- FIFO (First In, First Out) processing.
- Queue size and empty-queue checking.
- Queue synchronization with the SQLite database.
- Python integration using ctypes and a compiled DLL.

### 4.4 CPU Scheduling and Counter Management
- FCFS (First Come First Serve).
- SJF (Shortest Job First).
- Round Robin Scheduling.
- Non-Preemptive Priority Scheduling.
- Waiting-time and turnaround-time calculations.
- Scheduling comparison displayed on the staff dashboard.

### 4.5 Product Search and Navigation
- Search for supermarket products.
- Display product category, aisle, and section.
- Predefined supermarket graph.
- Breadth-First Search (BFS) for finding routes.
- Highlight the selected product's route and destination.

### 4.6 Customer Feedback
- Submit ratings and comments after checkout.
- Display customer feedback to staff.
- Feedback statistics and average ratings.

### 4.7 Product Requests
- Customers can request unavailable products.
- Staff can review and update product-request status.
- Customers can track their requests.

## 5. Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python Flask |
| Database | SQLite |
| Linked-list queue | C |
| C integration | Python ctypes |
| CPU scheduling | Python |
| Counter management | Python |
| Product navigation | Graphs and BFS |
| Version control | Git and GitHub |
| Development environment | Visual Studio Code |

## 6. Project Structure

```text
SmartQ/
│
├── app.py
├── database.py
├── linked_queue.py
├── smartq_engine.py
├── migrate_db.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── c_engine_lib/
│   ├── smartq_queue.c
│   └── smartq_queue.h
│
├── queue_engine/
│   ├── queue.c
│   ├── queue.h
│   ├── token.c
│   ├── token.h
│   └── smartq_linked_queue.dll
│
├── member3_modules/
│   └── counter_manager.py
│
├── scheduling/
│   └── cpu_scheduling.py
│
├── navigation/
│   ├── bfs.py
│   ├── map.py
│   └── products.py
│
├── templates/
│   ├── dashboard.html
│   ├── checkout.html
│   ├── feedback.html
│   ├── navigation.html
│   ├── products.html
│   ├── staff.html
│   └── ...
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── data/
```

*Note: The structure above highlights the main application files. Other supporting files and test files may also be present.*

## 7. Team Contributions

The project was developed by a four-member team.

| Member | Responsibility |
|---|---|
| Member 1 | Flask application, frontend, database integration |
| Member 2 | C-based linked-list queue and token management |
| Member 3 | Waiting-time calculation, counter management and scheduling algorithms |
| Member 4 | Product search, supermarket graph and BFS navigation |

## 8. Installation and Setup

### Prerequisites
- Python 3
- GCC compiler (for rebuilding the C library if required)
- Git
- Visual Studio Code

### Step 1: Clone the repository

```bash
git clone https://github.com/psliya46-creator/SmartQ.git
```

### Step 2: Open the project folder

```bash
cd SmartQ
```

### Step 3: Create a virtual environment

```bash
python -m venv venv
```

### Step 4: Activate the virtual environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 6: Run the application

```bash
python app.py
```

### Step 7: Open the application

Visit:

```text
http://127.0.0.1:5000
```

**Important:** The linked-list queue integration uses `queue_engine/smartq_linked_queue.dll`. The supplied DLL must be compatible with the operating system and Python process architecture. Rebuild the library when using an incompatible environment.

## 9. Testing and Validation

The integrated project has undergone functional and technical checks, including:

- C linked-list queue operations and FIFO tests.
- Queue synchronization with the database.
- Customer registration and login.
- Queue joining, readiness changes, cancellation and checkout.
- Staff queue management.
- CPU scheduling calculations.
- Product search and BFS navigation.
- Customer feedback submission.
- Product request submission and staff updates.
- Python syntax validation.
- Dependency validation.
- SQLite integrity and foreign-key checks.
- Flask route registration and duplicate-route checks.

## 10. Project Status

The four team modules have been integrated into the main SmartQ Flask application.

The core customer, staff, queue management, scheduling, product navigation, feedback, and product-request workflows have been implemented and tested.

The system currently operates as a prototype using a predefined supermarket layout and simulated checkout counters.

## 11. Limitations

- Product navigation uses a predefined supermarket graph and does not provide live indoor positioning.
- Checkout counters are simulated within the application.
- Queue waiting-time estimates depend on configured service-time assumptions.
- The compiled C DLL is platform-specific and may need rebuilding on another system.

## 12. Future Scope

- Integration with real supermarket billing counters.
- Live indoor positioning and navigation.
- Improved waiting-time prediction.
- Mobile application support.
- Deployment in an actual supermarket environment.
- Enhanced real-time notifications.

## 13. Conclusion

SmartQ demonstrates how data structures, algorithms, database systems, web technologies, and graph traversal can be combined to address practical supermarket challenges.

The project provides a prototype for digital queue management, product navigation, scheduling comparisons, and customer interaction through a unified web application.

---

**Developed as a four-member academic project by second-year Artificial Intelligence and Machine Learning students.**