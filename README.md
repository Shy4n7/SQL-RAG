# SQL RAG Chatbot

**A command line chatbot that answers questions about a training feedback database, with access rules enforced by SQLite instead of by the prompt.**

Built with LlamaIndex and Google Gemini. Admins can query everything. Trainers can only see their own feedback, without student names.

## Why it is interesting

Text-to-SQL lets a language model write the query, so telling the model "do not show other trainers" is not real protection. Here the restricted data is not reachable from the session at all:

- The database is opened read-only.
- Each session gets temporary views with only the rows and columns that role may see.
- A SQLite authorizer blocks any direct read of the tables behind those views.

## Results

These queries were run directly in a trainer session (trainer 1), as if the model had written them:

| Query | Result |
|---|---|
| `SELECT id, rating FROM v_feedback LIMIT 2` | Works, returns the trainer's own rows |
| `SELECT student_name FROM v_feedback` | Blocked: `no such column: student_name` |
| `SELECT * FROM v_feedback WHERE trainer_id = 4` | Returns no rows |
| `SELECT * FROM main.feedback` | Blocked: `access to feedback.id is prohibited` |
| `DELETE FROM main.feedback` | Blocked: `attempt to write a readonly database` |
| `DROP TABLE main.trainers` | Blocked: `attempt to write a readonly database` |

Answer quality and response time have not been benchmarked.

## Features

- **Two roles.** Admins query all data. Trainers get a chat grounded only in their own profile and feedback.
- **Fewer model calls.** Admin sessions start with the last three months of feedback in the prompt, so recent questions need one call. Older or aggregate questions fall back to text-to-SQL.
- **Follow-up questions.** The last five exchanges are kept, so "what about the others?" works.
- **Typo handling.** The login does fuzzy name matching, and the SQL prompt asks for partial matches.
- **Rate limit retries** when Gemini returns a 429 error.

## How it works

```mermaid
flowchart TD
    Start([User Logs In]) --> Choice{What is the User Role?}

    %% Trainer Path
    Choice -->|Trainer| InitTrainer[Query SQLite View for Trainer's Profile + Anonymized Feedback Once]
    InitTrainer --> LoopTrainer[Trainer Chat Loop]
    LoopTrainer --> InputTrainer[/User Inputs Question/]
    InputTrainer --> LLMTrainer(Single LLM API Call: Chat Completion with Trainer Context)
    LLMTrainer --> AnswerTrainer[/Display Personalized Answer/]
    AnswerTrainer --> LoopTrainer

    %% Admin Path
    Choice -->|Admin| InitAdmin[Initialize SQL Database Engine]
    InitAdmin --> LoadAdmin[Query sqlite for all Trainers + 3 Months of Recent Feedback]
    LoadAdmin --> LoopAdmin[Admin Chat Loop]
    LoopAdmin --> InputAdmin[/User Inputs Question/]
    
    %% Admin Smart Fallback
    InputAdmin --> LLMAdmin(API Call 1: Evaluates question against 3-Month Context)
    LLMAdmin --> RouteDecision{Is it recent under 3 months OR chitchat?}
    
    RouteDecision -->|Yes| AnswerAdmin[/Display Answer directly from Context/]
    
    RouteDecision -->|No / Exceeds 3 months| FallbackSQL[LLM outputs: NEED_SQL trigger]
    FallbackSQL --> LLM2(API Call 2: Text-to-SQL Translation)
    LLM2 --> RunSQL[Execute SQL Query on SQLite DB]
    RunSQL --> LLM3(API Call 3: Response Synthesis from SQL Result)
    LLM3 --> AnswerAdmin
    
    AnswerAdmin --> LoopAdmin
    
    %% Modern Stylings (Catppuccin Macchiato Palette)
    classDef default fill:#363a4f,stroke:#494d64,stroke-width:2px,color:#cad3f5
    
    classDef startNode fill:#b7bdf8,stroke:#8087de,stroke-width:2px,color:#24273a
    classDef trainerPath fill:#a6da95,stroke:#8aadf4,stroke-width:2px,color:#24273a
    classDef llmNode fill:#8aadf4,stroke:#5b82d7,stroke-width:2px,color:#24273a
    classDef router fill:#eed49f,stroke:#e5c890,stroke-width:2px,color:#24273a
    classDef sqlPath fill:#f5a97f,stroke:#e78284,stroke-width:2px,color:#24273a
    
    class Start startNode
    class InitTrainer,LoopTrainer,InputTrainer,AnswerTrainer trainerPath
    class LLMTrainer,LLMAdmin,LLM2,LLM3 llmNode
    class RouteDecision router
    class FallbackSQL,RunSQL sqlPath
```

## Database

`create_db.py` builds `profice.db` with invented sample data.

```mermaid
erDiagram
    trainers {
        INTEGER id PK
        TEXT name
        TEXT department
        INTEGER attendance "Attendance percentage (e.g. 95)"
    }
    feedback {
        INTEGER id PK
        INTEGER trainer_id FK "References trainers.id"
        TEXT student_name "Anonymized for Trainer view"
        TEXT feedback_text
        INTEGER rating "1 to 5 stars"
        TEXT created_at "Timestamp (YYYY-MM-DD)"
    }
    trainers ||--o{ feedback : "receives"
```

## Tech stack

Python, LlamaIndex, Google Gemini (`gemini-3.1-flash-lite`), SQLAlchemy, SQLite

## How to run

You need Python 3.10 or newer and a [Gemini API key](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/Shy4n7/SQL-RAG.git
cd SQL-RAG
pip install -r requirements.txt
python create_db.py
cp .env.example .env    # then add your key
python sql_chatbot.py
```

Choose Admin or Trainer (for example, `Akash K`), then ask a question. Type `exit` to stop.

## Limitations

- **There is no real login.** The role is picked from a menu, so anyone can choose Admin. The project shows how to limit what a role can read, not how to prove who someone is.
- The sample dates are fixed in 2026. As time passes, fewer rows fall inside the three-month window and more questions use the SQL path.
- There are no automated tests yet.

## What I learned

- **Put access rules in the database, not the prompt.** Temporary views and an authorizer hold even if the model writes a hostile query.
- **Text-to-SQL is not always the right tool.** It took three model calls per message. Loading a small recent slice into the prompt answers common questions in one.
- **Follow-up questions need rewriting.** "What is his attendance?" means nothing to a SQL generator until it is turned into a full question.
- **Exact matching breaks on real input.** People type "aksh" for "Akash", so partial and fuzzy matching matter.
- **Libraries move quickly.** I had to move from `llama-index-llms-gemini` to `llama-index-llms-google-genai` after the older package was deprecated.

## License

[MIT](LICENSE)
