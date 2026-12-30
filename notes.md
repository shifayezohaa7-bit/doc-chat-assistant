# Day 1: learning notes
- set up python, virtual environment , Git and GitHub
- Learned python file handling, strings, loops and dictionaries 
- Practised counting word frequency and sorting dictionary values.
- Confusing: Understanding lambda functions and how sorted() works.

# Day 2 - Gemini API Integration

## What I completed
- Created a Gemini API key using Google AI Studio.
- Stored the API key securely in a .env file.
- Added .env to .gitignore to protect sensitive information.
- Installed google-genai and python-dotenv.
- Created first_ai.py to send prompts to Gemini.
- Created chatbot.py with conversation memory.
- Implemented retry logic to handle temporary API failures.

## What I learned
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

# Day 4 – PDF Processing and Semantic Search

## 1. PDF Loading
- Used `pypdf` to extract text from PDF documents.
- Extracted text page by page.
- Stored page numbers along with extracted text.

## 2. Text Chunking
- Chunking means dividing a large document into smaller pieces.
- Smaller chunks help retrieve relevant information.
- Overlap preserves context between neighbouring chunks.
- Large chunks can mix unrelated topics.
- Very small chunks can lose important context.

## 3. Embeddings and Semantic Search
- Used Sentence Transformers with `all-MiniLM-L6-v2`.
- Converted document chunks and user questions into numerical vectors.
- Used cosine similarity to find the most relevant chunks.
- Displayed the top three results with similarity scores and page numbers.

## 4. Section-Aware Chunking
- Created `section_chunker.py`.
- Used regular expressions to identify numbered headings.
- Divided the PDF into topic-based sections.
- Used fixed-size chunking for sections that exceeded the maximum size.

## 5. Similarity Threshold
- Added a minimum similarity threshold of 0.15.
- Rejected results below the threshold.
- This helped prevent unrelated questions from returning irrelevant PDF content.
- Thresholds depend on the embedding model and document, so they require testing.

## 6. Key Learning
Compared character-based chunking with section-aware chunking. Section-aware chunking improved retrieval for some questions, but results still depend on how information is distributed across the document.


# Day 5 – Building a RAG Pipeline

## 1. What is RAG?
RAG stands for Retrieval-Augmented Generation. It combines document search with a generative AI model to answer questions using external information.

## 2. Three steps of RAG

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

## 3. Gemini Integration
- Created `llm.py` to make Gemini API calls reusable.
- Used `python-dotenv` to load the API key securely.
- Added retry handling for temporary API failures.
- Created `rag.py` to combine retrieval and generation.

## 4. Preventing Hallucinations
- Added a system prompt instructing Gemini to use only the provided context.
- Instructed Gemini not to guess when information is unavailable.
- Tested questions outside the PDF to check whether the assistant refuses unsupported answers.

## 5. Testing Results
Successfully tested six questions:
- DBC file definition.
- Vehicle speed communication.
- Tell-tale definition.
- Difference between CAN ID and signal.
- Capital of France.
- CAN baud rate.

The assistant answered document-related questions and refused unsupported questions.

## 6. Key Learning
Built a working Retrieval-Augmented Generation pipeline that combines Sentence Transformers, semantic search, PDF processing and Google's Gemini API.

# Day 6: ChromaDB Vector Store and Persistent Retrieval

## 1. What is a Vector Database?

A vector database stores numerical representations of information called embeddings. It helps retrieve information based on meaning rather than just matching exact words.

In this project, ChromaDB stores the embeddings of PDF text chunks and helps find relevant chunks when a user asks a question.

## 2. What is ChromaDB?

ChromaDB is a vector database used to store and search embeddings.

We used:
- `chromadb.PersistentClient()` to create a database that saves data on the laptop.
- `get_or_create_collection()` to create or reuse a collection.
- `collection.add()` to store document chunks, embeddings and metadata.
- `collection.query()` to retrieve similar document chunks.

## 3. What is Metadata?

Metadata is additional information stored alongside a document chunk.

For this project, we stored:
- PDF filename (`source`)
- PDF page number (`page`)

This allows the application to show where its answers came from.

## 4. Creating vector_store.py

Created `vector_store.py` to manage document storage and retrieval.

Main functions:

- `add_pdf()`: Reads a PDF, splits it into chunks, generates embeddings and stores them in ChromaDB.
- `search()`: Converts a question into an embedding and retrieves the most similar document chunks.
- `collection.count()`: Checks how many chunks are stored.

We used SHA-256 hashing to generate stable IDs for chunks and prevent the same PDF from being indexed repeatedly.

## 5. Persistent Storage and Duplicate Prevention

Used `chromadb.PersistentClient(path="chroma_db")` to save the database locally.

First run:
- Indexed 8 chunks from the PDF.
- Database contained 8 chunks.

Second run:
- Recognised that the PDF was already indexed.
- Skipped duplicate indexing.
- Database still contained 8 chunks.

Added `chroma_db/` to `.gitignore` because the local database files should not be uploaded to GitHub.

## 6. Python Version Compatibility Issue

Initially, the project used Python 3.15.

When installing ChromaDB, pip repeatedly tried different package versions because some dependencies did not have compatible prebuilt Windows installers. It eventually attempted to build NumPy 1.26.4 from source.

The installation failed because the computer did not have a C/C++ compiler required for that build.

**Solution:**
1. Installed Python 3.13.17.
2. Deleted the old Python 3.15 virtual environment.
3. Created a new virtual environment using Python 3.13.17.
4. Created `requirements.txt` containing the project's dependencies.
5. Installed the packages again using `pip install -r requirements.txt`.
6. Verified ChromaDB 1.5.9 and the other required libraries successfully.

The new Python environment resolved the installation compatibility problem.

## 7. Connecting ChromaDB to RAG

Updated `rag.py` to use `vector_store.py` instead of creating embeddings and searching them directly in memory.

The new workflow:

1. User asks a question.
2. ChromaDB retrieves relevant PDF chunks.
3. Retrieved chunks and their source information are added to the prompt.
4. Gemini generates an answer using the provided context.
5. The application displays the answer and its PDF source.

Added an `if __name__ == "__main__":` guard so the answer function can later be imported into the Streamlit application without starting the terminal chat loop.

## 8. Testing Results

| Test question | Result |
|---|---|
| What is a DBC file? | Correct answer, page 1 |
| What is a tell-tale? | Correct answer, pages 1 and 2 |
| What is the CAN baud rate? | Correctly stated that the information was not found |

The similarity search also returned a strong score of approximately 0.84 for the DBC question.

## 9. Key Learnings

- Understanding vector databases and persistent storage.
- Storing embeddings and metadata in ChromaDB.
- Using cosine similarity for semantic retrieval.
- Preventing duplicate document indexing.
- Managing Python dependencies using requirements.txt.
- Troubleshooting Python package compatibility issues.
- Connecting a persistent vector database to a RAG application.

**Day 6 Outcome:** Successfully built a persistent ChromaDB vector store and integrated it with the Gemini-powered PDF question-answering system.

# Day 7 – Multiple PDFs and Query Decomposition
## What I built
- Added support for indexing multiple PDF documents from the `data` folder.
- Indexed `automotive_electronics_can_bus_guide.pdf` and `photosynthesis.pdf`.
- Stored 186 chunks in ChromaDB: 8 from the automotive guide and 178 from the photosynthesis document.
- Added query decomposition to split complex questions into smaller questions.
- Retrieved and combined relevant results from multiple PDFs.
- Improved the system prompt to answer the parts it can find and identify missing information.
- Displayed source PDF names and page numbers with answers.

## Testing
- Asked about photosynthesis and received a relevant answer.
- Asked about an ECU and retrieved its definition from the automotive guide.
- Asked about a DBC file and received its definition.
- Asked a combined question involving photosynthesis and an ECU; the assistant answered both parts using two PDFs.
- Asked an unrelated question about Japan's capital; the assistant correctly refused to guess.

## What I learned
- Multiple documents can be stored and searched in one vector database.
- Query decomposition helps retrieve information for questions containing multiple topics.
- Source metadata helps identify where retrieved information came from.
- A document-based AI assistant should avoid answering questions using unsupported information.

## Day 7 outcome
Successfully implemented multi-PDF retrieval and query decomposition in the Doc Chat Assistant.


# Day 8 – Conversational Memory and Follow-up Questions

## 1. What I built

- Added conversational memory to the Doc Chat Assistant.
- Implemented a `rewrite_question()` function to understand follow-up questions.
- Used previous conversation history to identify what words like "it", "that", and "they" refer to.
- Added query rewriting using Gemini before searching ChromaDB.
- Updated the `answer()` function to accept conversation history.
- Limited conversation history to the last three exchanges to keep prompts manageable.
- Improved the system prompt to prevent the assistant from giving unsupported definitions.
- Added a history list to maintain questions and answers during a terminal session.

## 2. How conversational memory works

Previously, the assistant treated every question independently.

For example:

**Question 1:** What is a DBC file?

**Question 2:** Why is it useful?

The assistant could not understand what "it" referred to because it did not consider the previous question.

With conversational memory, Gemini rewrites the follow-up question into a standalone question:

`Why is a DBC file useful?`

The rewritten question is then sent to ChromaDB for relevant document retrieval.

## 3. Functions implemented

### rewrite_question()
- Takes the latest question and previous conversation history.
- Uses Gemini to rewrite incomplete follow-up questions.
- Converts context-dependent questions into standalone questions.

### split_question()
- Breaks multi-part questions into smaller questions.
- Helps retrieve information about different topics independently.

### retrieve_all()
- Searches ChromaDB using the rewritten or decomposed questions.
- Combines relevant results.
- Removes duplicate chunks and identifies strong matches.

### answer()
- Uses retrieved document chunks as context.
- Sends the context and question to Gemini.
- Generates an answer using document information.
- Returns relevant source filenames and page numbers.

## 4. Testing performed

| Test | Result |
|---|---|
| What is a DBC file? | Passed |
| Why is it useful? | Passed |
| What is photosynthesis? | Passed |
| Where does it happen? | Passed |
| What is an ECU? | Passed |
| And what is a tell-tale? | Passed |
| What is the capital of Japan? | Correctly refused |
| Why? (after Japan question) | Correctly refused |

### Example of question rewriting

Original question:

`How is it useful?`

Rewritten question:

`How is a DBC file useful?`

Original question:

`Where does it happen?`

Rewritten question:

`Where does photosynthesis happen?`

Original question:

`And what is a tell-tale?`

Rewritten question:

`What is a tell-tale in a vehicle?`

## 5. What I learned

- Conversational memory helps an AI assistant understand follow-up questions.
- Query rewriting converts incomplete questions into meaningful standalone questions.
- Previous questions and answers provide context for future interactions.
- Limiting conversation history helps control token usage.
- Retrieval-augmented generation can support multi-turn conversations.
- Every follow-up question requires an additional Gemini API call for rewriting, which is a trade-off for better conversational experience.

## 6. Challenges and improvements

- Without conversation history, follow-up questions containing pronouns can be difficult to understand.
- The assistant sometimes gives incomplete answers when a document mentions a technical term without defining it.
- Improved the system prompt to tell Gemini to acknowledge when a term is mentioned but not defined.
- Questions outside the uploaded documents are still handled through the refusal mechanism.

## Day 8 Outcome

Successfully implemented conversational memory and follow-up question handling in the Doc Chat Assistant. The application can now understand context-dependent questions and retrieve relevant information from multiple PDF documents.

# Day 9 – Streamlit Chat Interface

## 1. Objective
Build a web-based chat interface for the Doc Chat Assistant using Streamlit and connect it to the existing RAG pipeline.

## 2. What is Streamlit?
Streamlit is a Python framework used to build interactive web applications without needing HTML, CSS or JavaScript.

It allowed me to convert my Python-based RAG project into a web application.

## 3. Implementation

### Step 1: Installation
- Installed Streamlit using `pip install streamlit`.
- Added Streamlit to `requirements.txt`.
- Verified the installation using `streamlit --version`.

### Step 2: Test Web Page
- Created `test_page.py` to check whether Streamlit worked.
- Used `st.title()`, `st.text_input()` and `st.button()`.
- Successfully launched the test page in the browser.

### Step 3: Connecting RAG
- Created `app.py`.
- Imported the existing `answer()` function from `rag.py`.
- Connected the question input to the RAG pipeline.
- Displayed Gemini's answers and their PDF source citations.
- Successfully tested questions about DBC files and photosynthesis.
- Verified that unrelated questions were rejected when information was unavailable in the documents.

### Step 4: Conversational Chat Interface
- Replaced the basic question box with `st.chat_input()` and `st.chat_message()`.
- Used `st.session_state.messages` to preserve conversation history.
- Rebuilt question-answer history from previous messages and passed it to `answer()`.
- Stored source citations alongside individual assistant messages.

## 4. Important Concepts Learned

**Streamlit reruns:** Streamlit executes the Python script from top to bottom whenever a user interacts with a widget.

**Session State:** `st.session_state` stores information between reruns, allowing previous chat messages to remain visible.

**Chat History:** Previous user questions and assistant answers are converted into question-answer pairs and passed to the RAG pipeline. This allows the existing question-rewriting function to understand follow-up questions.

**Source Citations:** Each assistant response displays the PDF filename and page number used to generate the answer.

## 5. Testing and Results

| Test | Result |
|---|---|
| What is a DBC file? | Passed |
| Why is it useful? | Passed |
| What is photosynthesis? | Passed |
| Where does it happen? | Passed |
| Unrelated question (capital of Japan) | Passed |
| Conversation history | Working |
| Source citations | Working |

The chatbot successfully understood follow-up questions without requiring the user to repeat the topic.

## 6. Challenges and Learning
- Learned how Streamlit reruns applications after user interactions.
- Understood why session state is needed to preserve conversation history.
- Connected the existing RAG pipeline to a web interface without rewriting its core logic.
- Learned how to display chat messages and document citations.

## 7. Day 9 Outcome
Successfully developed a web-based conversational PDF assistant using Streamlit, integrated with ChromaDB, Sentence Transformers and Gemini.

The application supports multiple PDFs, conversational follow-up questions and source citations.