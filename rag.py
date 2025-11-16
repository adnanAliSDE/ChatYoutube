"""This system is typically well suited for large videos."""

# Workaround for dependency issues
import langchain

langchain.verbose = False
langchain.debug = False
langchain.llm_cache = None
# __________________________


from langchain_community.document_loaders import YoutubeLoader
from langchain_core.documents import Document
from langchain_text_splitters.character import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv


load_dotenv()
model_name = "sentence-transformers/all-mpnet-base-v2"
embedding_model = HuggingFaceEmbeddings(
    model_name=model_name,
    # model_kwargs={"device": "cpu"}
)  # Doc Loading(Transcripts)


def load_document(url: str) -> Document:
    """Takes URL of youtube video and returns the Document

    Args:
        url (str): _description_

    Returns:
        Document: _description_
    """
    loader = YoutubeLoader.from_youtube_url(url, add_video_info=False)
    return loader.load()


# Text Splitting
def split_text(document: Document) -> list[Document]:
    """returns chunks of document.

    Args:
        document (Document): _description_

    Returns:
        list[Document]: _description_
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,  # max chars per chunk
        chunk_overlap=200,
    )

    splitted_text = splitter.split_documents(document)
    return splitted_text


# 3. Vector Store
vector_store = Chroma(
    collection_name="chatYoutubeVideo",
    embedding_function=embedding_model,
)


def store_docs(docs: list[Document]) -> None:
    """Stores the documents in the vector store"""
    vector_store.add_documents(docs)


# 4. Retriever
# TODO: Implement hybrid retrieval.
def retrieve_docs(query: str) -> list[Document]:
    """Retrieves relevant documents using MMR.

    Args:
        query (str): _description_

    Returns:
        list[Document]: _description_
    """
    retriever = vector_store.as_retriever(k=5, search_type="mmr", lambda_mult=0.5)
    return retriever.invoke(query)


# 5.  Retrieval Augmented Generation (RAG)

from langchain_core.prompts import PromptTemplate
from langchain_together import ChatTogether
from langchain_core.output_parsers import StrOutputParser

model = ChatTogether(model="openai/gpt-oss-20b", temperature=0.5)


def generate_answer(query: str, context: list[Document] = None) -> str:
    """Takes the query and context mixes them and generates an answer.

    Args:
        query (str): Users query
        context (list[Document]): _description_

    Returns:
        str: _description_"""

    if not context:
        context = retrieve_docs(query)
    prompt = PromptTemplate(
        template="""Answer the user's query: {query}; Based on the provided context: {context}
        Here are some of the instructions you should follow while giving responses:
        1. Do not make things up unnecessarily, if the information in context is not enough to answer the question, Just say I don't know.try to be as grounded and factual as possible.
        2. If you find the user's query ambigous don't hallucinate just ask the user what he is trying to get the answer of.
        3. Answer to the point not providing any unnecessary information only giving response of what is necessary.
        """,
        input_variables=["query"],
        partial_variables={
            "context": "\n\n".join([doc.page_content for doc in context])
        },
    )
    chain = prompt | model | StrOutputParser()
    return chain.invoke({"query": query})


def init(url):
    document = load_document(url)
    splitted_text = split_text(document)
    store_docs(splitted_text)