# IELTS Speaking Part 1 - Personalized Answer Generator

AI-powered IELTS Speaking Part 1 answer generator that creates personalized sample answers based on student input.

## Features

- **Simple UI**: Freeform text input (English, Chinese, or mixed)
- **AI-Powered**: Uses OpenAI API to generate natural IELTS-style answers
- **Band 6.0-6.5 Level**: Maintains appropriate vocabulary and grammar
- **Vocabulary Extraction**: Auto-generates key vocabulary with Chinese translations
- **Multiple Interfaces**: Web UI, detailed UI, and CLI versions

## Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd ielts-speaking-generator

# Install dependencies
pip install streamlit openai python-dotenv
```

## Configuration

1. Create a `.env` file in the project root:
```
OPENAI_API_KEY=your_api_key_here
```

2. Get your API key from: https://platform.openai.com/api-keys

## Usage

### Web UI (Simple)

```bash
streamlit run ielts_simple_ui.py
```

Then open http://localhost:8501 in your browser.

### CLI Version

```bash
python ielts_personalized_answers.py
```

## Project Structure

- `ielts_simple_ui.py` - Main simplified web interface
- `ielts_personalized_answers.py` - Command-line interface
- `ielts_ui_generator.py` - Detailed web interface with forms
- `ielts_vocabulary_builder.py` - Vocabulary paragraph generator
- `ielts_answer_generator.py` - Individual answer generator

## Security

⚠️ **IMPORTANT**: Never commit `.env` files or API keys to git!
- `.env` files are protected by `.gitignore`
- Use environment variables for all sensitive data
- API keys are loaded from environment, not hardcoded

## License

MIT License - feel free to use for educational purposes!
