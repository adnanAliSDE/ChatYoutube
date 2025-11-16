# ChatYoutube

A Streamlit app that leverages LangChain to chat with YouTube videos using their transcripts.

## Features

- Upload YouTube video URLs.
- Extract and process video transcripts.
- Chat with the content of the videos using a conversational AI model.

## Installation

1. Clone the repository:

```bash
git clone git@github.com:adnanalisde/chatyoutube.git
cd chatyoutube
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows use `.venv\Scripts\activate`
```

3. Install the required packages:

```bash
pip install -r requirements.txt
```

4. Set up your environment variables:

- Create a `.env` file in the root directory using the .env.template.

## Implementation and Tech Stack

- **Streamlit**: For building the web application interface.
- **LangChain**: For managing the conversational AI model and processing the transcripts.
- **YouTube Transcript API**: For extracting transcripts from YouTube videos.
- **Google Gemini-2.5-flash**: For powering the conversational AI capabilities.

## Credits

- For the UI part github copilot has been used extensively to save time.

- The rag module has been written by myself following langchain documentation and the campusx course material.
