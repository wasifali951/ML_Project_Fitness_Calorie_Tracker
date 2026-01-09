# 🏋️ Fitness Calorie Tracker & Weight Prediction System - Technical Documentation

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Technologies & Libraries](#technologies--libraries)
3. [Machine Learning Model](#machine-learning-model)
4. [System Architecture](#system-architecture)
5. [Features & Functionality](#features--functionality)
6. [Data Structures](#data-structures)
7. [Algorithms & Formulas](#algorithms--formulas)
8. [Project Structure](#project-structure)
9. [How It Works](#how-it-works)

---

## 📌 Project Overview

**Fitness Calorie Tracker & Weight Prediction System** is a comprehensive web-based fitness tracking application that combines:
- **Data Analytics**: Track and visualize fitness metrics
- **Machine Learning**: Predict future weight based on calorie patterns
- **User Management**: Secure login/signup system
- **Interactive UI**: Modern, user-friendly Streamlit interface

The project enables users to monitor their daily calorie intake, calories burned through activities, track weight progress, and receive AI-powered weight predictions based on their historical data patterns.

### Key Objectives
- Track daily fitness metrics (calories, weight, activity)
- Provide scientific weight gain/loss planning
- Predict future weight using machine learning
- Visualize progress through charts and graphs
- Maintain user-specific data logs

---

## 🛠️ Technologies & Libraries

### Core Technologies
- **Python 3.x**: Primary programming language
- **Streamlit**: Web framework for building interactive web applications
- **CSV Files**: Lightweight data storage (no database required)

### Python Libraries

#### 1. **Streamlit** (`streamlit>=1.28`)
   - **Purpose**: Web application framework
   - **Usage**: 
     - UI components (buttons, inputs, charts)
     - Session state management
     - Page configuration
     - Data caching for performance

#### 2. **Pandas** (`pandas>=2.0`)
   - **Purpose**: Data manipulation and analysis
   - **Usage**:
     - Reading/writing CSV files
     - Data filtering and aggregation
     - DataFrame operations for daily logs
     - Data preprocessing for ML model

#### 3. **NumPy** (`numpy>=1.25`)
   - **Purpose**: Numerical computing
   - **Usage**:
     - Mathematical operations
     - Array handling in ML model
     - Statistical calculations

#### 4. **Scikit-learn** (`scikit-learn>=1.3`)
   - **Purpose**: Machine learning library
   - **Usage**:
     - Linear Regression model for weight prediction
     - Model training and prediction
     - Feature engineering support

#### 5. **Matplotlib** (`matplotlib>=3.7`)
   - **Purpose**: Data visualization
   - **Usage**:
     - Pie charts for calorie distribution
     - Bar charts for weekly progress
     - Custom plot styling

#### 6. **Joblib** (`joblib>=1.3`)
   - **Purpose**: Model serialization
   - **Usage**:
     - Saving trained ML models (`.pkl` files)
     - Loading pre-trained models
     - Model persistence

---

## 🤖 Machine Learning Model

### Algorithm: **Linear Regression**

#### Model Type
- **Supervised Learning**: Regression
- **Algorithm**: Linear Regression (from scikit-learn)
- **Learning Type**: Supervised Learning

#### Model Details

**File**: `model/weight_model.py`

**Function**: `predict_weight(df, target_days=7)`

#### Features (Input Variables)
1. **Days Since Start** (`days_since_start`)
   - Calculated as: `(current_date - first_recorded_date).days`
   - Represents time progression

2. **Net Calories** (`net_calories`)
   - Calculated as: `calories_intake - calories_burned`
   - Represents daily calorie balance
   - Positive = surplus, Negative = deficit

#### Target Variable (Output)
- **Weight** (kg): Body weight to be predicted

#### Model Training Process

```python
# Feature Engineering
df['days_since_start'] = (df['date'] - df['date'].min()).dt.days
df['net_calories'] = df['intake'] - df['burned']

# Prepare training data
X = df[['days_since_start', 'net_calories']]  # Features
y = df['weight']  # Target

# Train model
model = LinearRegression()
model.fit(X, y)
```

#### Prediction Process

```python
# Predict for future date
future_day = max_days + target_days
avg_net_calories = average of last 3 days' net calories
prediction = model.predict([[future_day, avg_net_calories]])
```

#### Model Requirements
- **Minimum Data Points**: 3 days of historical data
- **Data Quality**: Requires weight, intake, and burned calories
- **Assumptions**: 
  - Recent calorie patterns continue
  - Linear relationship between features and weight
  - No external factors (illness, medication, etc.)

#### Model Limitations
- Simple linear model (may not capture complex patterns)
- Requires consistent data entry
- Assumes linear weight change trend
- No consideration of metabolic variations

---

## 🏗️ System Architecture

### Architecture Type
**Client-Server Web Application**

```
User Browser
    ↓
Streamlit Server (app.py)
    ↓
    ├── Authentication Module
    ├── Data Management Module
    ├── ML Prediction Module
    └── Visualization Module
    ↓
CSV Files (Data Storage)
    ├── user.csv
    ├── daily_log.csv
    └── food_calories.csv
```

### Component Breakdown

1. **Frontend Layer** (Streamlit UI)
   - User interface components
   - Input forms and buttons
   - Charts and visualizations

2. **Application Layer** (app.py)
   - Business logic
   - Data processing
   - User session management

3. **ML Layer** (model/weight_model.py)
   - Model training
   - Prediction generation
   - Feature engineering

4. **Data Layer** (CSV files)
   - User credentials
   - Daily fitness logs
   - Food database

---

## ✨ Features & Functionality

### 1. **User Authentication**
- **Signup**: Create new user account
- **Login**: Authenticate existing users
- **Session Management**: Maintain logged-in state
- **Logout**: Clear session data

### 2. **Home Dashboard**
- Real-time calorie metrics (intake & burned)
- Current weight display
- Target comparison (delta values)
- Daily progress tracking

### 3. **Calorie Intake Analyzer**
- Multiple food input (comma-separated)
- Automatic calorie calculation
- Quantity-based calculations
- Target calorie guidance
- Food database lookup

### 4. **Calories Burned Estimator**
- Walking distance input
- Weight-based calculation
- Target calorie calculator
- Distance requirement calculator

### 5. **Weight Goal Planner**
- Current weight input
- Target weight setting
- Time period selection
- Daily calorie requirement calculation
- Food recommendations (high/low calorie)
- Scientific planning (7700 kcal = 1 kg rule)

### 6. **Progress Visualization**
- Today's calorie pie chart
- Weekly bar chart (last 7 days)
- Intake vs Burned comparison
- Trend analysis

### 7. **Machine Learning Prediction**
- Weight prediction for future dates
- Based on historical patterns
- Configurable prediction period (1-30 days)

---

## 📊 Data Structures

### 1. User Data (`data/user.csv`)
```csv
username,password
user1,pass123
user2,pass456
```

### 2. Daily Log (`data/daily_log.csv`)
```csv
date,weight,intake,burned,steps,distance,water_intake,sleep_hours,notes
2024-01-15,70.5,2200,500,8000,5.0,2.5,7.5,"Good day"
```

**Columns**:
- `date`: ISO format date (YYYY-MM-DD)
- `weight`: Body weight in kg
- `intake`: Total calories consumed
- `burned`: Total calories burned
- `steps`: Step count
- `distance`: Distance walked in km
- `water_intake`: Water consumed in liters
- `sleep_hours`: Sleep duration in hours
- `notes`: User notes

### 3. Food Database (`data/food_calories.csv`)
```csv
Food,Calories
Apple,52
Banana,89
Rice,130
```

**Columns**:
- `Food`: Food item name
- `Calories`: Calories per 100g

---

## 🧮 Algorithms & Formulas

### 1. Calorie Intake Calculation
```
Calories = (Calories_per_100g / 100) × Quantity_in_grams
```

**Example**:
- Food: Rice (130 kcal/100g)
- Quantity: 200g
- Calories = (130/100) × 200 = 260 kcal

### 2. Calories Burned (Walking)
```
Calories_Burned = Weight(kg) × Distance(km) × 0.9
```

**Example**:
- Weight: 70 kg
- Distance: 5 km
- Calories = 70 × 5 × 0.9 = 315 kcal

### 3. Required Distance for Target Calories
```
Required_Distance = Target_Calories / (Weight × 0.9)
```

### 4. Weight Change Planning
```
Total_Calories_Needed = Weight_Change(kg) × 7700
Daily_Calories = Total_Calories_Needed / Days
```

**Scientific Basis**: 1 kg of body fat ≈ 7700 kcal

**Example** (Weight Loss):
- Current: 75 kg, Target: 70 kg
- Difference: -5 kg
- Total: -5 × 7700 = -38,500 kcal
- Daily (30 days): -38,500 / 30 = -1,283 kcal/day deficit

### 5. Machine Learning Prediction
```
Weight_predicted = LinearRegression(
    days_since_start,
    average_net_calories
)
```

**Net Calories**:
```
Net_Calories = Intake - Burned
```

---

## 📁 Project Structure

```
fitness_calorie_tracker/
│
├── app.py                          # Main application file
├── requirements.txt                # Python dependencies
├── README.md                       # Basic project readme
├── PROJECT_DOCUMENTATION.md        # This file
│
├── data/                           # Data storage directory
│   ├── user.csv                    # User credentials
│   ├── daily_log.csv               # Daily fitness logs
│   ├── food_calories.csv           # Food database
│   └── user_history.csv            # Historical user data
│
└── model/                          # Machine learning models
    ├── __init__.py                 # Package initialization
    ├── weight_model.py             # Weight prediction model
    └── calorie_model.pkl            # Pre-trained model (if exists)
```

---

## 🔄 How It Works

### Application Flow

1. **Initialization**
   - Load Streamlit configuration
   - Initialize session state
   - Check authentication status

2. **Authentication Flow**
   ```
   User → Login/Signup → Verify Credentials → Set Session → Main App
   ```

3. **Daily Logging Flow**
   ```
   User Input → Calculate Values → Check Existing Entry → 
   Update/Create Entry → Save to CSV
   ```

4. **ML Prediction Flow**
   ```
   Load Historical Data → Feature Engineering → 
   Train/Use Model → Generate Prediction → Display Result
   ```

### Data Flow Example: Logging Calorie Intake

1. User enters food names and quantities
2. System looks up calories per 100g from `food_calories.csv`
3. Calculates total calories: `(calories/100) × quantity`
4. Checks if today's entry exists in `daily_log.csv`
5. If exists: Updates intake value
6. If not: Creates new entry
7. Saves to CSV file
8. Displays success message

### ML Prediction Flow

1. User requests prediction for N days
2. System loads `daily_log.csv`
3. Validates minimum data (≥3 days)
4. Feature engineering:
   - Calculate days since start
   - Calculate net calories
5. Train Linear Regression model
6. Predict future weight using:
   - Future day number
   - Average net calories (last 3 days)
7. Display prediction with confidence info

---

## 🎯 Key Design Decisions

### Why Linear Regression?
- **Simplicity**: Easy to understand and implement
- **Interpretability**: Clear relationship between features and target
- **Low Data Requirement**: Works with minimal data points
- **Fast Training**: Quick model training and prediction
- **Suitable for Trends**: Good for linear weight change patterns

### Why CSV Storage?
- **Simplicity**: No database setup required
- **Portability**: Easy to backup and transfer
- **Readability**: Human-readable format
- **Lightweight**: Suitable for small-scale applications
- **Academic Focus**: Demonstrates data handling without complexity

### Why Streamlit?
- **Rapid Development**: Quick UI creation
- **Python Native**: No separate frontend/backend
- **Built-in Components**: Charts, inputs, widgets included
- **Interactive**: Real-time updates
- **Deployment**: Easy to deploy and share

---

## 📈 Performance Considerations

### Data Handling
- **Caching**: Streamlit `@st.cache_data` for frequently accessed data
- **Incremental Updates**: Updates existing entries instead of duplicates
- **Data Validation**: Checks for empty data and missing files

### Model Performance
- **Training Time**: < 1 second (small dataset)
- **Prediction Time**: < 0.1 seconds
- **Memory Usage**: Minimal (CSV-based, no large datasets)

### Limitations
- **Scalability**: CSV files not suitable for large user bases
- **Concurrency**: No handling for simultaneous writes
- **Data Integrity**: Basic error handling

---

## 🔐 Security Considerations

### Current Implementation
- **Plain Text Passwords**: Stored without encryption (academic use)
- **Session-Based Auth**: Uses Streamlit session state
- **No SQL Injection**: CSV-based (not applicable)
- **File-Based Storage**: Local file access only

### Recommended Improvements
- Password hashing (bcrypt, hashlib)
- Database migration (SQLite/PostgreSQL)
- Input validation and sanitization
- Rate limiting for login attempts
- HTTPS for production deployment

---

## 🚀 Future Enhancements

### Machine Learning
- [ ] Advanced models (Random Forest, XGBoost)
- [ ] Multi-feature prediction (muscle mass, body fat %)
- [ ] Time series analysis (LSTM, ARIMA)
- [ ] Personalized recommendations

### Features
- [ ] Mobile app integration
- [ ] Social features (sharing, challenges)
- [ ] Meal planning suggestions
- [ ] Exercise library and tracking
- [ ] Export reports (PDF, Excel)

### Technical
- [ ] Database migration (SQLite/PostgreSQL)
- [ ] REST API development
- [ ] Docker containerization
- [ ] CI/CD pipeline
- [ ] Unit and integration tests

---

## 📚 Learning Outcomes

This project demonstrates:
- ✅ **Web Application Development** with Streamlit
- ✅ **Data Management** with Pandas and CSV
- ✅ **Machine Learning Integration** in web apps
- ✅ **Data Visualization** with Matplotlib
- ✅ **User Authentication** and session management
- ✅ **Feature Engineering** for ML models
- ✅ **Linear Regression** implementation
- ✅ **Full-Stack Development** (frontend + backend in Python)

---

## 👥 Developers

- **22-NTU-CS-1227** – Umer Moazzam
- **22-NTU-CS-1229** – Wasif Ali
- **22-NTU-CS-1191** – Bilal Afzal

---

## 📝 License

This project is created for **academic and learning purposes only**.

---

## 📧 Contact & Support

For questions or issues, please refer to the project repository or contact the development team.

---

**Last Updated**: 2024
**Version**: 1.0
**Status**: Active Development

