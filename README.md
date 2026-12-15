# NoteSphere AI

A Streamlit study and research assistant inspired by NotebookLM. Upload documents, ask questions grounded in their contents, and generate summaries, study guides, and practice MCQs.

## Features

- Upload PDF, DOCX, TXT, and Markdown files
- Extract document text and split it into overlapping chunks
- TF-IDF retrieval to find relevant excerpts
- Ask questions using a Groq-hosted chat model
- Display source filename and page references in answers
- Generate summaries, study guides, and practice MCQs
- Download generated study material as Markdown

> This is an educational MVP, not a feature-complete NotebookLM replacement. PDF text extraction may not work on scanned/image-only PDFs. Answers can still be wrong; verify important information against the original source.

## 1. Requirements

- Python 3.10 or newer
- A GitHub account
- A Groq API key
- A Streamlit Community Cloud account for deployment

## 2. Run locally

### Windows PowerShell

```powershell
git clone https://github.com/YOUR-USERNAME/notesphere-ai.git
cd notesphere-ai

py -m venv .venv
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

If PowerShell blocks activation, run this for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

### Add your API key

Create a folder named `.streamlit` (already included) and create:

`.streamlit/secrets.toml`

Put this inside it:

```toml
GROQ_API_KEY = "paste_your_groq_api_key_here"
GROQ_MODEL = "llama-3.3-70b-versatile"
OPENAI_BASE_URL = "https://api.groq.com/openai/v1"
```

Alternatively, copy `.env.example` to `.env` and add your key there.

**Never paste your API key into `app.py`, commit it to GitHub, or share it in screenshots.** The real `secrets.toml` and `.env` files are ignored by Git.

### Start the app

```powershell
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

## 3. Upload and use documents

1. Open the app.
2. Upload one or more supported documents in the sidebar.
3. Click **Process uploaded sources**.
4. Ask a question in the chat box.
5. Use the right-side panel to generate a summary, study guide, or practice MCQs.

The app searches the extracted text and sends only the most relevant excerpts to the language model. Citations identify the source file and extracted page number. DOCX/TXT/Markdown content is treated as page 1 (tables in DOCX may be separate extracted sections).

## 4. Push the project to GitHub

Create a new **public or private** GitHub repository named `notesphere-ai` (do not add a README if you already have this one).

In the project folder:

```powershell
git init
git add .
git status
git commit -m "Initial NoteSphere AI app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/notesphere-ai.git
git push -u origin main
```

Check `git status` before committing. Make sure `.env` and `.streamlit/secrets.toml` are not listed.

## 5. Deploy with Streamlit Community Cloud

1. Sign in to Streamlit Community Cloud.
2. Choose **Create app** and connect your GitHub account.
3. Select your `notesphere-ai` repository, branch `main`, and main file `app.py`.
4. Open the app's **Advanced settings / Secrets** area.
5. Add the TOML settings shown in the local secrets example, using your real API key.
6. Deploy.

Do not put secrets in GitHub repository files. Add them in Streamlit's Secrets settings.

## 6. Configure another OpenAI-compatible provider

The app uses the OpenAI Python SDK with a configurable API base URL. Set these values in `.streamlit/secrets.toml` or environment variables:

- `GROQ_API_KEY`: provider API key
- `GROQ_MODEL`: model name available to your provider account
- `OPENAI_BASE_URL`: provider's OpenAI-compatible API endpoint

Despite the variable name `GROQ_API_KEY`, the app can be adapted to another OpenAI-compatible provider by changing the key variable/configuration and endpoint.

## Project structure

```text
notesphere-ai/
├── .streamlit/
│   └── config.toml
├── tests/
│   └── test_utils.py
├── app.py
├── utils.py
├── requirements.txt
├── .gitignore
├── .env.example
└── README.md
```

## Troubleshooting

- **Missing API key:** confirm the key is in `.streamlit/secrets.toml` locally or Streamlit Cloud Secrets after deployment.
- **401 / authentication error:** check that the API key is correct and active.
- **Model not found:** set `GROQ_MODEL` to a model currently enabled for your provider account.
- **Rate limit / quota error:** wait and retry, or check your provider account limits.
- **Scanned PDF has no text:** OCR is not included in this first version. Use a text-based PDF or add OCR in a later version.
- **Package installation issue:** use Python 3.10+ and reinstall with `pip install -r requirements.txt`.

## Privacy

Uploaded documents are processed in the running app session and relevant text excerpts are sent to the configured AI provider when you ask questions or generate material. Do not upload confidential or sensitive documents unless you understand and accept the provider's data handling terms. This starter does not provide persistent user accounts or encrypted document storage.
