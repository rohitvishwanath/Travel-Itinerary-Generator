from dotenv import load_dotenv
load_dotenv()

import os



# Changed to free HuggingFace embeddings
from langchain_huggingface import HuggingFaceEmbeddings

from langchain_groq import ChatGroq
from langchain_community.vectorstores import FAISS
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import PromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter


from langchain_community.utilities import OpenWeatherMapAPIWrapper

weather = OpenWeatherMapAPIWrapper()

# 1. LLM Setup (Groq – still free tier)
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.7,
    groq_api_key=os.getenv("GROQ_API_KEY")
)

# 2. Free Embeddings (no OpenAI quota needed)
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    # Uncomment if you have GPU: model_kwargs={"device": "cuda"}
)

# 3. Dummy data (your test text)
# ... (keep imports the same, add these if missing)
from langchain_community.document_loaders import DirectoryLoader, TextLoader, PyPDFLoader

# Load all files from data/ folder
loader = DirectoryLoader(
    "data/",
    glob="**/*.*",                      # matches .txt, .md, etc.
    loader_cls=TextLoader,
    loader_kwargs={"encoding": "utf-8"},  # ← This fixes it!
    recursive=True,
    silent_errors=False                     # optional: shows skipped files
)

docs_raw = loader.load()

print(f"Loaded {len(docs_raw)} raw documents from data/")


# 4. Vector store
vectorstore = FAISS.from_documents(docs_raw, embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

# 5. Prompt
prompt_template = """
You are a helpful travel expert. Use the following context to create a personalized itinerary.
Include: daily plan for the requested number of days, estimated budget, weather note (assume current season), 
and booking suggestion links (e.g., Booking.com, TripAdvisor).

Context: {context}

Current weather in the city: {weather}

User query: {input}



Answer in a friendly, structured format with markdown headings.
"""

PROMPT = PromptTemplate(
    template=prompt_template, input_variables=["context", "input","weather"]
)


# 6. Modern LCEL RAG chain
combine_docs_chain = create_stuff_documents_chain(llm=llm, prompt=PROMPT)
qa_chain = create_retrieval_chain(retriever, combine_docs_chain)

# Test function
def generate_itinerary(query, city="Paris"):
    try:
        current_weather = weather.run(f"{city},FR")  # FR for France accuracy
    except Exception as e:
        current_weather = f"Weather unavailable ({str(e)})"

    result = qa_chain.invoke({
        "input": query,
        "weather": current_weather   # pass to prompt
    })
    return result["answer"]

if __name__ == "__main__":
    test_query = "Plan a 3-day romantic trip to Paris for a couple on a medium budget."
    print("Generated Itinerary:\n")
    print(generate_itinerary(test_query))