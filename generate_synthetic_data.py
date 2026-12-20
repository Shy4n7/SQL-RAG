import csv
import random

# Realistic synthetic data pools
colleges = [
    "PSG College of Technology", 
    "Coimbatore Institute of Technology", 
    "Government College of Technology"
]

departments = {
    "PSG College of Technology": ["Computer Applications", "Information Technology"],
    "Coimbatore Institute of Technology": ["Computer Science & Engineering", "Data Science"],
    "Government College of Technology": ["Information Technology", "Computer Science"]
}

courses = {
    "Computer Applications": "MCA",
    "Information Technology": "B.Tech IT",
    "Computer Science & Engineering": "B.E. Computer Science",
    "Data Science": "M.Sc Data Science",
    "Computer Science": "B.E. Computer Science"
}

trainers = {
    "MCA": ["Dr. Kumar", "Dr. Vikram"],
    "B.Tech IT": ["Prof. Priya S", "Dr. Vikram"],
    "B.E. Computer Science": ["Dr. Arjun", "Dr. Kumar"],
    "M.Sc Data Science": ["Dr. Vikram", "Dr. Arjun"]
}

batches = ["2026-B01", "2026-B02"]

first_names = ["Arun", "Divya", "Kavin", "Meera", "Rahul", "Priya", "Sanjay", "Anjali", "Vikram", "Deepa", "Hari", "Sowmya", "Rajesh", "Nisha", "Manoj"]
last_names = ["K", "S", "R", "M", "P", "A", "N", "J", "B", "T"]

feedbacks = {
    5: [
        "Outstanding teaching! The explanation of database queries was incredibly clear.",
        "Excellent pace and clear code walk-throughs. The trainer is very supportive.",
        "Really enjoyed the hands-on lab sessions on React. Concepts were made simple.",
        "Excellent explanation of complex algorithms using real-world analogies.",
        "Great support during project reviews. The feedback was very constructive."
    ],
    4: [
        "Very good mentoring. Coding examples were clear and easy to follow.",
        "Clear and engaging delivery. The trainer is approachable and answers all doubts.",
        "Good practical sessions. The exercises helped consolidate the lecture concepts.",
        "Helpful materials and exercises. Solid course structure and delivery.",
        "The pacing was mostly fine, and the assignments were highly useful."
    ],
    3: [
        "The lecture content was good, but the lab session felt slightly rushed.",
        "Average training. The slides could be better organized with cleaner diagrams.",
        "The trainer knows the concepts well, but sometimes goes a bit fast.",
        "Doubt clearing was fine, but we need more coding examples in class.",
        "The speed was moderate, but advanced topics like middleware were confusing."
    ],
    2: [
        "Pacing was too fast. The trainer jumped straight to code without explaining basics.",
        "Slides were messy and hard to read. Class started late on several occasions.",
        "The coding exercises were too advanced for beginners and needed more hints.",
        "Difficult to follow. The trainer spoke too fast and skipped slide explanations.",
        "Not enough support during lab hours. Students were left stuck on basic errors."
    ],
    1: [
        "Very poor organization. The trainer was unprepared and could not run the demo.",
        "Completely unhelpful sessions. Questions in the chat were ignored.",
        "Explanation was extremely confusing. There was no structure to the classes.",
        "Worst experience. The slides did not match the syllabus and exercises were broken.",
        "The class was messy. Trainer could not explain why standard loops failed to execute."
    ]
}

def generate_dataset(filename="synthetic_feedback.csv", num_rows=60, negative_only=False, positive_only=False):
    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        
        # Header row matching the backend parse keys
        writer.writerow([
            "Student Name", 
            "College", 
            "Department", 
            "Course", 
            "Trainer", 
            "Batch", 
            "Rating", 
            "Feedback Text"
        ])
        
        for i in range(num_rows):
            # Select College
            college = random.choice(colleges)
            # Select Department based on College
            dept = random.choice(departments[college])
            # Select Course based on Department
            course = courses[dept]
            # Select Trainer based on Course
            trainer = random.choice(trainers[course])
            # Select Batch
            batch = f"{course.replace(' ', '')}-{random.choice(batches)}"
            
            # Select Rating
            if negative_only:
                rating = random.choices([2, 1], weights=[50, 50], k=1)[0]
            elif positive_only:
                rating = random.choices([5, 4], weights=[50, 50], k=1)[0]
            else:
                rating = random.choices([5, 4, 3, 2, 1], weights=[35, 30, 20, 10, 5], k=1)[0]
            
            # Select feedback comment based on rating
            feedback_text = random.choice(feedbacks[rating])
            
            # Generate student name
            student_name = f"{random.choice(first_names)} {random.choice(last_names)}"
            
            writer.writerow([
                student_name,
                college,
                dept,
                course,
                trainer,
                batch,
                rating,
                feedback_text
            ])
            
    print(f"Successfully generated {num_rows} rows of synthetic feedback data in '{filename}'!")

if __name__ == "__main__":
    generate_dataset("synthetic_feedback.csv", 60, negative_only=False, positive_only=False)
    generate_dataset("negative_feedback.csv", 30, negative_only=True, positive_only=False)
    generate_dataset("positive_feedback.csv", 30, negative_only=False, positive_only=True)
