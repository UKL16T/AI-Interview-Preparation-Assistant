# 🎯 AI Interview Preparation Assistant

An AI-powered mock interview platform that helps candidates prepare for job interviews through personalized questions, real-time answer evaluation, and AI-generated feedback.

The application analyzes a candidate's resume and generates interview questions based on their skills, projects, experience, target job role, interview type, and selected difficulty level.

---
## 🌐 Live Demo

🚀 Try the deployed application here:

https://ai-interview-preparation-assistant-ukl16t.streamlit.app/
## 🚀 Project Overview

Preparing for interviews can be difficult because candidates often do not know what questions may be asked based on their resume and target job role.

The **AI Interview Preparation Assistant** solves this problem by creating a personalized mock interview experience using Generative AI.

The application:

- Reads the candidate's resume
- Generates personalized interview questions
- Conducts an interactive mock interview
- Evaluates each answer using AI
- Provides an answer score
- Identifies strengths and improvement areas
- Suggests better answers
- Generates a final interview performance report

---

## ✨ Features

### 📄 Resume Analysis
Candidates can upload their resume in PDF format. The application extracts the resume content and uses it to personalize the interview.

### 🎯 Role-Based Interview

Users can select their target job role, including:

- Data Analyst
- Software Developer
- Data Scientist
- AI/ML Engineer
- Business Analyst
- Web Developer
- Python Developer

### 🎤 Interview Types

The application supports:

- Technical Interview
- HR Interview
- Mixed Interview

### 🔥 Difficulty Levels

Candidates can choose:

- Easy
- Medium
- Hard

### 🤖 AI-Generated Questions

The AI generates personalized interview questions using:

- Resume skills
- Projects
- Internships
- Work experience
- Target job role
- Interview type
- Difficulty level

### 💬 Interactive Mock Interview

Questions are presented one at a time to simulate an actual interview.

The candidate enters an answer before moving to the next question.

### 📊 AI Answer Evaluation

Every answer is evaluated by Generative AI.

The system provides:

- Score out of 10
- Strengths of the answer
- Areas for improvement
- Suggested better answer

### 📈 Live Interview Progress

The application displays:

- Current question
- Completed questions
- Current average score
- Interview progress

### 🏆 Final Performance Report

After completing the interview, the application generates a performance summary containing:

- Overall score
- Percentage
- Performance level
- Question-wise scores
- Candidate answers
- AI feedback
- Suggested improved answers

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| Google Gemini API | Generative AI and LLM functionality |
| PyPDF | Resume PDF text extraction |
| python-dotenv | Environment variable management |

---

## 🧠 How AI Is Used

Generative AI is used in two major stages of the application.

### 1. Personalized Question Generation

The candidate's resume, target role, interview type, and difficulty level are provided to the AI model.

The AI then generates interview questions specifically for that candidate.

### 2. Answer Evaluation

Each candidate answer is sent to the AI evaluator along with the interview question and target job role.

The AI evaluates the response and generates:

- Score
- Strengths
- Improvement suggestions
- Better example answer

---

## 🔄 Application Workflow

```text
User Opens Application
        ↓
Upload Resume (PDF)
        ↓
Extract Resume Text
        ↓
Select Target Job Role
        ↓
Select Interview Type
        ↓
Select Difficulty Level
        ↓
AI Generates Personalized Questions
        ↓
Mock Interview Starts
        ↓
Candidate Answers Question
        ↓
AI Evaluates Answer
        ↓
Score + Feedback + Better Answer
        ↓
Next Question
        ↓
Final Performance Report
```

---

## 📂 Project Structure

```text
AI_INTERVIEW_ASSISTANT/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── .env
```

### `app.py`

Contains the main Streamlit application, resume processing, AI integration, interview flow, answer evaluation, and performance report.

### `requirements.txt`

Contains the Python libraries required to run the project.

### `.env`

Stores the Gemini API key locally.

**Important:** The `.env` file should never be uploaded to a public GitHub repository.

### `.gitignore`

Prevents sensitive and unnecessary files such as `.env` from being uploaded to GitHub.

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open Project Directory

```bash
cd AI_INTERVIEW_ASSISTANT
```

### 3. Install Required Libraries

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Gemini API Key

Create a `.env` file inside the project directory.

```text
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

Replace `YOUR_GEMINI_API_KEY` with your actual API key.

Never publish your API key on GitHub.

### 5. Run the Application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

---

## 💡 Example Use Case

Suppose a candidate uploads a resume containing:

- Python
- SQL
- Power BI
- Pandas
- Data Analysis projects

and selects:

```text
Target Role: Data Analyst
Interview Type: Technical
Difficulty: Medium
```

The AI may generate questions related to SQL, Python, Power BI, data cleaning, data visualization, and projects mentioned in the candidate's resume.

The candidate answers each question and receives immediate AI-generated feedback.

---

## 🔐 Security

The Gemini API key is stored using environment variables.

The `.env` file is excluded from version control using `.gitignore`.

This prevents sensitive API credentials from being exposed publicly.

---

## 🔮 Future Enhancements

Future versions of the application can include:

- Voice-based interviews
- Speech-to-text answers
- AI interviewer voice
- Webcam-based interview practice
- Interview history
- User authentication
- Database integration
- Downloadable PDF performance reports
- Company-specific interview preparation
- Communication and confidence analysis

---

## 🎯 Project Objective

The objective of this project is to use Generative AI to create an intelligent and personalized interview preparation platform.

Instead of providing generic interview questions, the system adapts the interview according to the candidate's resume, target role, interview type, and difficulty level.

This helps candidates identify weaknesses, improve their responses, and prepare more effectively for real-world interviews.

---

## 👨‍💻 Developed By

**Udit Kaushik**

## ⭐ Conclusion

The AI Interview Preparation Assistant demonstrates how Generative AI can be applied to solve a practical problem.

By combining resume analysis, personalized question generation, interactive mock interviews, AI-based answer evaluation, and performance reporting, the application provides candidates with a complete interview preparation experience.
