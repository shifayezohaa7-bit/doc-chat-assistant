# Day 1: learning notes
- set up python, virtual environment , Git and GitHub
- Learned python file handling, strings, loops and dictionaries 
- Practised counting word frequency and sorting dictionary values.
- Confusing: Understanding lambda functions and how sorted() works.

## Day 2 - Gemini API Integration

### What I completed
- Created a Gemini API key using Google AI Studio.
- Stored the API key securely in a .env file.
- Added .env to .gitignore to protect sensitive information.
- Installed google-genai and python-dotenv.
- Created first_ai.py to send prompts to Gemini.
- Created chatbot.py with conversation memory.
- Implemented retry logic to handle temporary API failures.

### What I learned
- How APIs allow applications to communicate.
- How to connect Python with Google Gemini.
- How to load environment variables using dotenv.
- How to send prompts and receive AI responses.
- How conversation history works using lists.
- How to handle API errors using try-except and retries.

# Day 3: Text embiddings 
- What is an embedding? An embedding converts text into a list of numbers (vector) that represents its meaning.

- Similar meaning = close numbers: Texts with similar meanings have vectors that are close to each other, even if they use different words.

- Why is it better than keyword search? It finds information based on meaning rather than requiring the exact words used in the document and question.


1. Embeddings convert text into numerical vectors.
2. Sentence Transformers generates embeddings.
3. all-MiniLM-L6-v2 creates 384-dimensional embeddings.
4. Cosine similarity measures how similar two vectors are.
5. Semantic search finds documents based on meaning,
   not just exact keyword matches.
6. Top-k retrieves the k most similar results.
7. Semantic search may return related but not always
   factually correct results.