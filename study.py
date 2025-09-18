from flask import Flask, render_template, request
import pandas as pd
from datetime import datetime, timedelta

app = Flask(__name__)

# Route for homepage
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Fetching form data
        topics = []
        topic_list = request.form.getlist('topic')
        hours_needed = request.form.getlist('hours_needed')
        difficulty = request.form.getlist('difficulty')
        deadlines = request.form.getlist('deadline')

        for i in range(len(topic_list)):
            # Ensure inputs are valid, otherwise skip or use default values
            try:
                if topic_list[i] and hours_needed[i] and difficulty[i] and deadlines[i]:
                    topics.append({
                        'topic': topic_list[i],
                        'hours_needed': int(hours_needed[i]) if hours_needed[i] else 0,
                        'difficulty': int(difficulty[i]) if difficulty[i] else 1,  # Default difficulty 1
                        'deadline': deadlines[i]
                    })
            except ValueError:
                continue  # Skip this entry if conversion fails

        if not topics:
            return "No valid input provided. Please fill out all fields."

        # Convert topics list to DataFrame
        df = pd.DataFrame(topics)
        df['deadline'] = pd.to_datetime(df['deadline'])

        # Sort by deadline and difficulty (higher difficulty first)
        df = df.sort_values(by=['deadline', 'difficulty'], ascending=[True, False])

        available_study_hours = int(request.form['available_hours']) if request.form['available_hours'] else 4  # Default 4 hours
        today = datetime.now()

        # Generate study plan
        study_plan = create_study_plan(df, available_study_hours, today)
        return render_template('schedule.html', study_plan=study_plan)
    return render_template('index.html')

# Function to create a study plan
def create_study_plan(df, available_hours, today):
    total_days = (df['deadline'].max() - today).days
    days_plan = {}

    for day in range(total_days):
        current_day = today + timedelta(days=day)
        day_plan = []
        hours_left = available_hours
        
        for i, row in df.iterrows():
            if row['hours_needed'] > 0 and hours_left > 0:
                if row['hours_needed'] <= hours_left:
                    day_plan.append({"topic": row['topic'], "hours": row['hours_needed']})
                    hours_left -= row['hours_needed']
                    df.loc[i, 'hours_needed'] = 0
                else:
                    day_plan.append({"topic": row['topic'], "hours": hours_left})
                    df.loc[i, 'hours_needed'] -= hours_left
                    hours_left = 0

        days_plan[current_day.strftime("%Y-%m-%d")] = day_plan
    return days_plan

# Run the Flask app
if __name__ == "__main__":
    app.run(debug=True)
