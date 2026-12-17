# GitHub and deployment

Commit step by step as you understand and test each part:

    git init
    git add .gitignore .env.example requirements.txt
    git commit -m "Set up project"
    git add generate_data.py data
    git commit -m "Add sample facts dataset"
    git add app.py prompts
    git commit -m "Add quiz generator app and prompts"
    git add README.md DEPLOY.md test-log.md expert-review.md
    git commit -m "Add documentation and test templates"

Create an empty GitHub repo, then:

    git remote add origin <your-repo-url>
    git branch -M main
    git push -u origin main

Streamlit Community Cloud: share.streamlit.io, create app, choose the repo and `app.py`.
In Advanced settings > Secrets, add:

    GROQ_API_KEY = "your key"
