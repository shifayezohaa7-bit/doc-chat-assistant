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

 ## Day 4 – PDF Processing and Semantic Search

### 1. PDF Loading
- Used `pypdf` to extract text from PDF documents.
- Extracted text page by page.
- Stored page numbers along with extracted text.

### 2. Text Chunking
- Chunking means dividing a large document into smaller pieces.
- Smaller chunks help retrieve relevant information.
- Overlap preserves context between neighbouring chunks.
- Large chunks can mix unrelated topics.
- Very small chunks can lose important context.

### 3. Embeddings and Semantic Search
- Used Sentence Transformers with `all-MiniLM-L6-v2`.
- Converted document chunks and user questions into numerical vectors.
- Used cosine similarity to find the most relevant chunks.
- Displayed the top three results with similarity scores and page numbers.

### 4. Section-Aware Chunking
- Created `section_chunker.py`.
- Used regular expressions to identify numbered headings.
- Divided the PDF into topic-based sections.
- Used fixed-size chunking for sections that exceeded the maximum size.

### 5. Similarity Threshold
- Added a minimum similarity threshold of 0.15.
- Rejected results below the threshold.
- This helped prevent unrelated questions from returning irrelevant PDF content.
- Thresholds depend on the embedding model and document, so they require testing.

### 6. Key Learning
Compared character-based chunking with section-aware chunking. Section-aware chunking improved retrieval for some questions, but results still depend on how information is distributed across the document.


## Day 5 – Building a RAG Pipeline

### 1. What is RAG?
RAG stands for Retrieval-Augmented Generation. It combines document search with a generative AI model to answer questions using external information.

### 2. Three steps of RAG

**Retrieve**
- Convert the user's question into an embedding.
- Compare it with document chunk embeddings.
- Retrieve the most relevant chunks using cosine similarity.

**Augment**
- Add the retrieved document content to the prompt.
- Include the user's question and relevant page information.

**Generate**
- Send the augmented prompt to Gemini.
- Gemini generates a natural-language answer based on the retrieved context.

### 3. Gemini Integration
- Created `llm.py` to make Gemini API calls reusable.
- Used `python-dotenv` to load the API key securely.
- Added retry handling for temporary API failures.
- Created `rag.py` to combine retrieval and generation.

### 4. Preventing Hallucinations
- Added a system prompt instructing Gemini to use only the provided context.
- Instructed Gemini not to guess when information is unavailable.
- Tested questions outside the PDF to check whether the assistant refuses unsupported answers.

### 5. Testing Results
Successfully tested six questions:
- DBC file definition.
- Vehicle speed communication.
- Tell-tale definition.
- Difference between CAN ID and signal.
- Capital of France.
- CAN baud rate.

The assistant answered document-related questions and refused unsupported questions.

### 6. Key Learning
Built a working Retrieval-Augmented Generation pipeline that combines Sentence Transformers, semantic search, PDF processing and Google's Gemini API.