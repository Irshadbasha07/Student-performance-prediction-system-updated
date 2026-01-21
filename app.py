from flask import Flask, render_template, request, jsonify
import joblib
import pandas as pd
import numpy as np

app = Flask(__name__, template_folder='.')

# Load Model
model = joblib.load('student_performance_model.pkl')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        
        # Extract features
        parental_education = data.get('parentalEducation')
        attendance_percentage = float(data.get('attendancePercentage'))
        previous_year_percentage = float(data.get('previousYearPercentage'))
        study_hours = int(data.get('studyHours'))
        internet_access = data.get('internetAccess') # 'No' or 'Yes'
        
        # Preprocessing (same as training)
        edu_map = {'None': 0, 'Primary': 1, 'Secondary': 2, 'Higher': 3}
        # Handle case sensitivity just in case
        p_edu = edu_map.get(parental_education, 0)
        
        net_map = {'No': 0, 'Yes': 1}
        net_acc = net_map.get(internet_access, 0)
        
        # Create DF for prediction
        input_data = pd.DataFrame([{
            'parentalEducation': p_edu,
            'AttendancePercentage': attendance_percentage,
            'PreviousYearPercentage': previous_year_percentage,
            'StudyHoursPerWeek': study_hours,
            'InternetAccess': net_acc
        }])
        
        # Generate Suggestions
        suggestions = []
        if attendance_percentage < 75:
            suggestions.append("Your attendance is low. Try to attend more classes to improve your understanding.")
        if study_hours < 10:
            suggestions.append("Consider increasing your weekly study hours. Consistent practice helps!")
        if previous_year_percentage < 60:
            suggestions.append("Review previous year's concepts to build a stronger foundation.")
        if internet_access == 'No':
            suggestions.append("If possible, utilize school or public library internet resources for additional learning materials.")
        if not suggestions:
            suggestions.append("Great job! Keep up the good work and maintain your current study habits.")

        
        prediction = model.predict(input_data)[0]
        
        return jsonify({
            'success': True, 
            'presentPercentage': round(prediction, 2),
            'details': {
                'name': data.get('studentName'),
                'rollNumber': data.get('rollNumber'),
                'parentalEducation': parental_education,
                'attendance': attendance_percentage,
                'studyHours': study_hours,
                'previousPercentage': previous_year_percentage,
                'internetAccess': internet_access
            },
            'suggestions': suggestions
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
