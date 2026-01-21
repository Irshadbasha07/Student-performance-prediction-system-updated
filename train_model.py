import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, r2_score
import joblib

# 1. Load data
try:
    df = pd.read_csv('student_data(7).csv')
except FileNotFoundError:
    print("Error: student_data(7).csv not found.")
    exit()

# 2. Preprocessing
# Map Categorical Variables
# ParentalEducation: None-0, Primary-1, Secondary-2, Higher-3
edu_map = {'None': 0, 'Primary': 1, 'Secondary': 2, 'Higher': 3}
df['parentalEducation'] = df['parentalEducation'].map(edu_map)

# InternetAccess: No-0, Yes-1
net_map = {'No': 0, 'Yes': 1}
df['InternetAccess'] = df['InternetAccess'].map(net_map)

# Select features
features = ['parentalEducation', 'AttendancePercentage', 'PreviousYearPercentage', 'StudyHoursPerWeek', 'InternetAccess']
target = 'PresentPercentage'

X = df[features]
y = df[target]

# 3. Train Test Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Model Pipeline & Hyperparameter Tuning
pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('regressor', HistGradientBoostingRegressor(random_state=42))
])

param_grid = {
    'regressor__max_iter': [100, 200, 300],
    'regressor__learning_rate': [0.01, 0.05, 0.1, 0.2],
    'regressor__max_depth': [3, 4, 5, None],
    'regressor__l2_regularization': [0, 0.1, 0.5]
}

print("Starting Grid Search...")
grid_search = GridSearchCV(pipeline, param_grid, cv=5, scoring='neg_mean_absolute_error', n_jobs=-1)
grid_search.fit(X_train, y_train)

# 5. Best Model
best_model = grid_search.best_estimator_
print(f"Best Parameters: {grid_search.best_params_}")

# 6. Evaluate
y_pred = best_model.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"Model Trained Successfully.")
print(f"MAE: {mae:.2f}")
print(f"R2 Score: {r2:.2f}")

# 7. Save Model
joblib.dump(best_model, 'student_performance_model.pkl')
print("Model saved to student_performance_model.pkl")
