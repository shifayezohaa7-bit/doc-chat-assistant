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

# Day 10 – PDF Upload, ChromaDB Integration and Improved RAG Retrieval

## Today's Objective

The main objective was to make the Doc Chat Assistant more interactive and capable of handling multiple PDF documents uploaded directly by the user.

Until now, the application mainly worked with PDFs already present in the project. Today, I improved it so users can upload their own PDF files, store their document embeddings in ChromaDB, and ask questions based on the uploaded documents.

I also improved document retrieval, chunking, question handling and source citations to make the application more reliable.

---

## 1. Implementing PDF Upload Functionality

**File updated: `app.py`**

- Integrated Streamlit's `st.file_uploader()` to allow users to upload PDF files directly from their computer.
- Configured the uploader to accept PDF files only.
- Enabled multiple PDF uploads using `accept_multiple_files=True`.
- Created an `uploads` directory to store uploaded PDF files.
- Used Python's `os` module to create the upload directory automatically if it did not already exist.
- Used `os.path.basename()` to obtain the uploaded file name.
- Saved uploaded PDF files locally using Python's file-handling functionality.

### Why this was needed

Previously, users had to manually place PDF documents inside the project directory.

With this improvement, users can select PDFs from their own computer without modifying the project files manually.

---

## 2. Integrating ChromaDB for Document Storage

**File updated: `vector_store.py`**

Integrated ChromaDB as the vector database for storing and retrieving document information.

### What I implemented

- Created a persistent ChromaDB client using `PersistentClient`.
- Configured a persistent database directory named `chroma_db`.
- Created or accessed a collection for storing document chunks and their embeddings.
- Used the Sentence Transformer model `all-MiniLM-L6-v2` to convert text into numerical vector embeddings.
- Stored document chunks, their embeddings and metadata in ChromaDB.
- Used metadata to keep track of the original PDF file name and page number.

### Understanding the process

When a PDF is uploaded:

1. The PDF is read and its text is extracted.
2. The extracted text is divided into smaller chunks.
3. Each chunk is converted into a numerical embedding.
4. The embedding is stored in ChromaDB.
5. Metadata containing the source filename and page number is stored along with the chunk.

This allows the application to retrieve relevant information later without repeatedly processing the entire PDF.

### Why ChromaDB?

ChromaDB is a vector database that stores embeddings and allows similarity-based searching.

It helps retrieve document chunks that are semantically related to a user's question rather than relying only on exact keyword matches.

---

## 3. Preventing Duplicate PDF Indexing

Implemented duplicate checking to avoid repeatedly indexing the same PDF.

- Used the existing ChromaDB collection to check which documents were already indexed.
- Added session-state tracking using `st.session_state.processed` in Streamlit.
- Prevented the same uploaded file from being processed repeatedly during application reruns.
- Displayed appropriate success or informational messages depending on whether the document was newly added or already indexed.

This improves efficiency and avoids unnecessary embedding generation.

---

## 4. Displaying Indexed Documents

**File updated: `app.py`**

Added an Indexed Files section in the sidebar.

- Retrieved document metadata from ChromaDB using `collection.get()`.
- Extracted the source filenames from the stored metadata.
- Displayed the list of indexed PDFs in the Streamlit sidebar.
- Displayed a message when no documents were available.

Users can now see which documents are available for searching.

---

## 5. Implementing Multiple PDF Support

Improved the application to work with multiple PDF documents simultaneously.

Tested the application with:

1. `automotive_electronics_can_bus_guide.pdf`
2. `ece1001_syllabus.pdf`
3. `photosynthesis.pdf`

The application can index and retrieve information from different documents through the same ChromaDB collection.

This makes the assistant useful for different subjects and document types instead of being restricted to one PDF.

---

## 6. Implementing Document-Specific Search

**Files updated: `vector_store.py`, `rag.py` and `app.py`**

Added a document selection feature in the Streamlit sidebar.

Implemented a dropdown using `st.selectbox()` with the following options:

- All documents
- Individual indexed PDF files

### Backend changes

Updated the `search()` function in `vector_store.py` to accept an optional `source` parameter.

Used ChromaDB metadata filtering:

`where = {"source": source}`

This ensures that when a particular PDF is selected, the search retrieves chunks only from that document.

Updated the retrieval functions in `rag.py` to pass the selected source to the search function.

### Result

Users can now:

- Search across all indexed documents.
- Restrict searches to a particular PDF.
- Avoid retrieving unrelated information from other documents.

---

## 7. Improving the PDF Chunking Strategy

**File updated: `section_chunker.py`**

During testing, I noticed that some important information was being divided incorrectly between chunks.

### Problems identified

- Recommended textbook lists were divided into separate chunks.
- Section headings such as Text Books and References were separated from their corresponding content.
- Module 6 information was split across two PDF pages.
- Total instructional hours were divided across a page boundary.
- Some numbered content was incorrectly identified as a new section heading.

### Improvements implemented

**A. Improved heading detection**

Used Python regular expressions (`re`) to identify meaningful section headings.

Added heading patterns for:

- Module numbers
- Text Books
- References
- Mode of Evaluation
- TOTAL HOURS

Modified the heading pattern to avoid treating every numbered line as a separate heading.

**B. Cross-page chunking**

Previously, each PDF page was processed separately.

Modified the chunking strategy to join text from multiple pages while retaining page markers.

This allows information that continues across page boundaries to remain together.

**C. Merging smaller sections**

Introduced a minimum section size (`MIN_SIZE`) to merge smaller sections with neighbouring content.

**D. Handling larger sections**

Used a maximum chunk size and overlapping text windows to divide longer sections without losing too much context.

**E. Preserving page information**

Maintained page metadata so the application could display the correct source page when answering questions.

### Debugging tool

Created `inspect_chunks.py` to inspect individual chunks and verify how the PDF content was divided.

This helped identify whether retrieval problems were caused by incorrect chunking or by the search and answer-generation process.

---

## 8. Improving Question Processing and Retrieval

**File updated: `rag.py`**

Made several improvements to the existing Retrieval-Augmented Generation (RAG) pipeline.

### A. Follow-up question rewriting

Implemented `rewrite_question()`.

- Uses recent conversation history.
- Converts incomplete follow-up questions into standalone questions.
- Resolves references such as "it", "that" and "they".

Example:

First question: What is a DBC file?

Follow-up: Why is it useful?

Rewritten question: Why is a DBC file useful?

### B. Multi-part question splitting

Implemented `split_question()`.

- Identifies questions containing multiple parts.
- Separates them into simpler questions.
- Retrieves relevant chunks for each sub-question.
- Combines the retrieved results.

This improves retrieval for questions that require information from different sections or documents.

### C. Retrieval threshold

Introduced a similarity threshold to filter out chunks that are not sufficiently relevant to the user's question.

Only chunks meeting the configured threshold are considered for answer generation.

### D. Strong-match selection

Used a strong-match ratio to identify chunks that are sufficiently close to the best retrieval result.

This also helps determine which chunks should be considered for source citations.

---

## 9. Improving Answer Accuracy and Preventing Hallucinations

Updated the system prompt used by Gemini.

The assistant is instructed to:

- Answer using only the context retrieved from the PDFs.
- Avoid guessing or adding external information.
- Identify missing information when a document does not contain an answer.
- Answer the available parts of multi-part questions.
- Keep responses short and clear.

Also implemented a retry mechanism.

### Question correction

Created `clean_question()` to correct spelling mistakes and expand informal text-speak.

Example:

Original: "wat is a tel tale"

Corrected: "What is a tell-tale?"

If the initial retrieval produces no answer, the application attempts retrieval again using the corrected question.

This makes the application more tolerant of informal user input.

---

## 10. Improving Source Citations

Initially, some correct answers displayed irrelevant PDF citations.

For example, a question about electrical engineering textbooks sometimes returned a citation from the photosynthesis PDF.

To improve this, implemented an answer-to-chunk overlap check.

### What it does

- Extracts meaningful words from the generated answer.
- Compares them with the words present in each retrieved document chunk.
- Calculates the proportion of overlapping words.
- Uses the overlap threshold to identify chunks that better support the generated answer.

Also implemented limits on the number of cited pages per document and the total number of displayed sources.

This improves citation relevance, although word overlap is still a heuristic and does not guarantee that every citation fully supports every claim.

---

## 11. Adding a Clear Chat Feature

**File updated: `app.py`**

Added a Clear Chat button in the sidebar.

Implemented:

- `st.button()` to trigger the action.
- Reset `st.session_state.messages` to an empty list.
- Used `st.rerun()` to refresh the application.

This allows users to start a new conversation without deleting their indexed PDF documents.

---

## 12. Testing and Debugging

Tested the application using multiple PDF documents and different question types.

### Test categories

**A. Direct document questions**

- Which textbooks are recommended?
- What is the mode of evaluation?
- What is a DBC file?
- What is photosynthesis?

**B. Questions involving multiple sections**

- What are the three objectives of the course?
- What is covered in Module 6?
- What is the total number of instructional hours?

**C. Cross-document questions**

- What is an ECU, and which module covers transformers?
- What is chlorophyll, and what is a DBC file?

**D. Follow-up questions**

- What is Module 2 about?
- How many hours is it?
- What about Module 5?

**E. Informal questions**

- wat is a tel tale
- tell me abt module 3

**F. Questions with missing information**

Tested questions about information that was not available in the uploaded PDFs to check whether the assistant avoided making up answers.

### Problems discovered and resolved

| Problem | Solution |
|---|---|
| PDF upload was not available | Added Streamlit PDF uploader |
| Repeated document processing | Added duplicate checks |
| Documents were not independently searchable | Implemented ChromaDB metadata filtering |
| Textbook entries were separated | Improved heading detection |
| Module 6 was incomplete | Implemented cross-page chunking |
| Total instructional hours were not retrieved | Added a dedicated TOTAL HOURS heading |
| Informal questions failed | Added question correction and retry |
| Irrelevant sources appeared | Added answer-to-chunk overlap checking |
| Chat history could not be cleared | Added Clear Chat functionality |

### Final Testing Outcome

Successfully verified:

- PDF uploads from the local computer.
- Storage of document chunks and embeddings in ChromaDB.
- Multiple PDF indexing.
- Document-specific search.
- Retrieval of all three recommended textbooks.
- Retrieval of course objectives.
- Retrieval of complete Module 6 information.
- Retrieval of total instructional hours (45).
- Retrieval of the mode of evaluation.
- Retrieval of CAN bus and DBC-related information.
- Retrieval of photosynthesis information.
- Follow-up questions and informal input.
- More relevant source citations.

All previously identified failing test questions were successfully resolved.

---

## 13. Files Worked On

| File | Purpose |
|---|---|
| `app.py` | Streamlit interface, PDF uploads, document list, document filtering and Clear Chat |
| `vector_store.py` | ChromaDB integration, embedding generation, document storage and similarity search |
| `rag.py` | Retrieval pipeline, question rewriting, question splitting, answer generation and citations |
| `section_chunker.py` | Improved section-based and cross-page PDF chunking |
| `inspect_chunks.py` | Debugging and inspecting generated PDF chunks |
| `uploads/` | Stores uploaded PDF files |
| `chroma_db/` | Stores the persistent ChromaDB vector database |

---

## 14. Key Concepts Learned

1. **Vector Databases:** Learned how ChromaDB stores embeddings and retrieves semantically similar document chunks.
2. **Metadata Filtering:** Understood how metadata can restrict searches to specific documents.
3. **PDF Processing:** Learned how document layout and page boundaries affect text extraction and chunking.
4. **Regular Expressions:** Used regex patterns to identify meaningful section headings.
5. **Cross-Page Chunking:** Understood how to preserve information that continues across PDF pages.
6. **RAG Pipeline:** Improved my understanding of the relationship between document ingestion, chunking, embedding generation, retrieval and LLM-based answer generation.
7. **Prompt Engineering:** Improved the system prompt to reduce unsupported answers.
8. **Citation Validation:** Learned that retrieving a relevant chunk and citing a supporting chunk are two different problems.
9. **Debugging:** Learned to inspect individual chunks and test retrieval before changing the language model prompt.
10. **Streamlit Session State:** Used session state to maintain conversation history and track processed uploads.

---

## Final Outcome – Day 10

Successfully upgraded the Doc Chat Assistant into a multi-document PDF question-answering application.

The application now allows users to upload PDFs from their computers, automatically process and index their contents, store embeddings persistently in ChromaDB, search across multiple documents or select individual PDFs, and receive context-based answers with source citations.

Also improved the reliability of the system through better chunking, question correction, follow-up handling, document filtering and retrieval testing.

**Main achievement:** Built a more complete and interactive RAG application that can work with different PDF documents instead of relying on a fixed set of manually added files.


# Exam Question Generator

### 1. Objective
Added an Exam Question Generator feature to Doc Chat Assistant that generates important exam-oriented practice questions from uploaded PDF documents.

Unlike normal RAG chat, which retrieves only a few relevant chunks, this feature retrieves the complete document content (or samples it evenly for very large PDFs) to identify important topics.

### 2. Changes in vector_store.py
- Added `get_source_chunks(source)`.
- Retrieves all chunks belonging to a selected PDF from ChromaDB.
- Sorts chunks by page number and chunk ID.
- Returns document text along with page metadata.
- Updated the sorting logic to handle different chunk ID formats safely using `_id_number()`.

### 3. Created exam.py
Created a separate module to handle exam question generation.

**Important components:**

- `MAX_CHARS`: Limits the document content sent to Gemini to approximately 100,000 characters.
- `SYSTEM_PROMPT`: Instructs Gemini to behave like an experienced university examiner and generate questions only from the provided study material.
- `STYLES`: Defines different question formats for 2, 5 and 10 marks.
- `build_material()`: Retrieves and combines document chunks in page order. Very long documents are sampled evenly.
- `generate_questions()`: Generates questions based on the selected document, marks and question count.

### 4. Question Types

**2-mark questions**
- Definitions
- What is...?
- List...
- State...
- Short differentiations
- Expected answers: approximately 2–3 sentences.

**5-mark questions**
- Explain...
- Describe...
- Differentiate between...
- Write short notes on...
- Expected answers: approximately 5–6 points or one page.

**10-mark questions**
- Detailed explanations of major topics.
- Questions with sub-parts (a) and (b).
- Questions involving diagrams, code and examples where supported by the material.
- Expected answers: detailed, long-form responses.

### 5. Streamlit Integration (app.py)
- Added a new Exam Questions panel in the sidebar.
- Users can select an uploaded PDF.
- Added a marks selector for 2, 5 and 10 marks.
- Added an option to select the number of questions.
- Added a checkbox to include short answer hints.
- Added a Generate Questions button.
- Generated questions appear directly in the chat history.
- Added exam-question keyword detection in normal chat to redirect users to the new panel.

### 6. Testing and Debugging
- Tested the feature using `Linux_kernel.pdf`.
- Initially encountered a chunk ID sorting error because the code assumed every chunk ID ended with a numeric suffix.
- Fixed the issue by sorting primarily by page number and safely extracting the numeric portion of chunk IDs.
- Tested question generation separately for 2, 5 and 10 marks.
- Verified that generated questions covered topics such as:
  - Loadable Kernel Modules (LKMs).
  - Major and minor numbers.
  - udev.
  - Character device drivers.
  - Static and dynamic allocation.
- Verified that answer hints were relevant to the source material.

### 7. Improvements Identified
- Updated the prompt to place 10-mark question sub-parts on separate lines.
- Page references should be treated as approximate and checked against the original PDF.
- Similar topics may appear across different mark categories because each category is generated independently.

### 8. Final Outcome
Successfully integrated an Exam Question Generator into Doc Chat Assistant.

The application now supports:
1. Uploading and indexing PDF documents.
2. Asking questions using RAG.
3. Filtering searches by document.
4. Generating important 2, 5 and 10-mark practice questions.
5. Generating short answer hints.
6. Keeping generated questions in chat history.

**Note:** Generated questions are practice suggestions based on document content, not guaranteed predictions of actual examination questions.


# Day 12: RAG Evaluation and Reliability Testing

## Objective

Until Day 12, I tested the Doc Chat Assistant manually by asking questions and checking its answers. The goal was to create an automatic evaluation script that tests the RAG system and prints PASS or FAIL for each question.

This helps identify problems after code changes and measure how reliably the application answers questions using uploaded PDFs.

## 1. Created `eval.py`

Created a separate Python file called `eval.py` to evaluate the RAG pipeline.

The script contains 14 test questions covering:
- Automotive electronics and CAN bus concepts.
- ECE syllabus information.
- Photosynthesis.
- Typographical errors in user questions.
- Questions whose answers are not available in the uploaded documents.

Each test contains:
- A question.
- Expected keywords that should appear in the answer.
- `None` for questions where the system should refuse to answer.

## 2. Evaluation Logic

The evaluation script imports the existing `answer()` function from `rag.py`.

For every test question, it:

1. Records the starting time.
2. Sends the question to the RAG system.
3. Receives the generated answer and source information.
4. Checks whether the answer contains the expected keywords.
5. Checks whether unsupported questions are refused.
6. Prints PASS or FAIL.
7. Calculates the average answer time.

The script also includes a small delay between requests to avoid exceeding Gemini API rate limits.

## 3. Test Cases

The 14 test cases covered:

**Automotive Electronics and CAN Bus**
- Definition of a DBC file.
- Contents of a CAN message.
- Meaning of a signal.
- Definition of a tell-tale.
- Handling a misspelled question about a tell-tale.

**ECE Syllabus**
- Module 3 instructional hours.
- Total instructional hours.
- Recommended textbooks.
- Mode of evaluation.
- Special machines covered in Module 4.

**Other Documents**
- Definition of photosynthesis.

**Unsupported Questions**
- Capital of Japan.
- Baud rate of CAN.
- Name of the course instructor.

The unsupported questions were included to check whether the assistant avoids generating answers that are not supported by its documents.

## 4. Initial Evaluation Results

The first evaluation run produced:

- Total test questions: 14
- Passed: 14
- Failed: 0
- Accuracy: 100%
- Average answer time: 3.3 seconds

**Result: 14/14 tests passed.**

## 5. Debugging Gemini API Rate Limits

During the first evaluation, Gemini returned a `429 RESOURCE_EXHAUSTED` error.

This happened because the free-tier API request limit was exceeded.

The existing retry mechanism helped the application recover, but the retry delay was shorter than the time requested by Gemini.

**Improvements made in `llm.py`:**
- Introduced a `WAITS` list with retry delays of 10 and 35 seconds.
- Allowed up to three attempts.
- Added shorter error messages to avoid printing large error logs.
- Returned `None` if all attempts failed.

**Improvement made in `eval.py`:**
- Increased the delay between test questions from 2 seconds to 5 seconds.

These changes made evaluation more reliable under API rate limits.

## 6. Second Evaluation Results

After implementing the retry and delay improvements, the evaluation was run again.

- Total test questions: 14
- Passed: 14
- Failed: 0
- Accuracy: 100%
- Average answer time: 3.8 seconds

**Final result: 14/14 tests passed (100%).**

Two successful evaluation runs provided confidence that the system was consistently passing the selected test cases.

## 7. What I Learned

- How to create an automated evaluation script for a RAG application.
- How to test expected answers using keyword-based checks.
- How to test whether an AI assistant refuses unsupported questions.
- How to measure average response time.
- How to identify and handle Gemini API rate-limit errors.
- How retry mechanisms and request delays improve reliability.
- Why automated tests are useful after modifying an existing application.

## 8. Limitations

The evaluation uses keyword matching, so passing a test does not guarantee that the entire answer is factually correct or well written.

Manual checking is still necessary to verify answer quality, context relevance and source accuracy.

The 100% result applies only to the 14 selected test cases, not every possible question.

## 9. Final Outcome

Successfully created `eval.py` and evaluated the Doc Chat Assistant using 14 questions.

**Evaluation: 14/14 passed (100%).**

The project now has an automated testing mechanism for checking answer quality, unsupported-question handling and response time.

This completes the Day 12 evaluation task.