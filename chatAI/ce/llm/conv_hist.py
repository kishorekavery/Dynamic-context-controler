from langchain.chains.history_aware_retriever import create_history_aware_retriever
from langchain.chains.retrieval import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from .llm_util import llm
from ..doc_search.faiss_rag import search_faiss

llm = llm
retriever = search_faiss

def create_history_aware_retriever_chain(llm, retriever):
    def get_contextualize_prompt():
        contextualize_q_system_prompt = (
            "Given a chat history and the latest user question "
            "which might reference context in the chat history, "
            "formulate a standalone question which can be understood "
            "without the chat history. Do NOT answer the question, "
            "just reformulate it if needed and otherwise return it as is."
        )
        return ChatPromptTemplate.from_messages(
            [
                ("system", contextualize_q_system_prompt),
                MessagesPlaceholder("chat_history"),
                ("human", "{input}"),
            ]
        )
    
    contextualize_q_prompt = get_contextualize_prompt()
    return create_history_aware_retriever(llm, retriever, contextualize_q_prompt)


def create_qa_chain(llm):
    def get_qa_prompt():
        system_prompt = (
            "You are an assistant for question-answering tasks. "
            "Use the following pieces of retrieved context to answer "
            "the question. If you don't know the answer, say that you "
            "don't know. Use three sentences maximum and keep the "
            "answer concise."
            "\n\n"
            "{context}"
        )
        return ChatPromptTemplate.from_messages(
            [
                ("system", system_prompt),
                MessagesPlaceholder("chat_history"),
                ("human", "{input}"),
            ]
        )
    
    qa_prompt = get_qa_prompt()
    return create_stuff_documents_chain(llm, qa_prompt)


def create_rag_chain(history_aware_retriever, question_answer_chain):
    return create_retrieval_chain(history_aware_retriever, question_answer_chain)


def get_session_history(store, session_id: str) -> BaseChatMessageHistory:
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
    return store[session_id]


def create_conversational_rag_chain(rag_chain,store):
    def get_session(session_id):
        return get_session_history(store, session_id)
    
    return RunnableWithMessageHistory(
        rag_chain,
        get_session,
        input_messages_key= 'input',
        history_messages_key="chat_history",
        output_messages_key="answer",
    )

store = {}
history_aware_retriever = create_history_aware_retriever_chain(llm, retriever)
question_answer_chain = create_qa_chain(llm)
rag_chain = create_rag_chain(history_aware_retriever, question_answer_chain)
conversational_rag_chain = create_conversational_rag_chain(rag_chain, store)

    