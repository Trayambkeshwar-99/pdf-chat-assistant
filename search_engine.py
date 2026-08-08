import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Words that usually don't help with document search
QUESTION_WORDS = {
    "what", "who", "where", "when", "why", "how",
    "is", "are", "was", "were", "do", "does", "did",
    "the", "a", "an", "this", "that", "these", "those",
    "tell", "me", "give", "please", "can", "you",
    "about", "from", "in", "on", "of", "to", "for",
    "document", "pdf", "file"
}


def clean_question(question):
    """
    Remove common question words so that
    meaningful keywords remain.
    """

    words = re.findall(r"\b[a-zA-Z0-9]+\b", question.lower())

    useful_words = [
        word for word in words
        if word not in QUESTION_WORDS
    ]

    return " ".join(useful_words)


def is_summary_question(question):

    summary_words = [
        "summary",
        "summarize",
        "summarise",
        "overview",
        "main idea",
        "main topic",
        "about",
        "discuss",
        "document about",
        "pdf about"
    ]

    question = question.lower()

    return any(word in question for word in summary_words)


def search_documents(question, pages, top_k=3):

    if not pages:
        return []

    # -----------------------------------------
    # SUMMARY / OVERVIEW QUESTIONS
    # -----------------------------------------

    if is_summary_question(question):

        # Use the first few pages as an overview.
        # This is useful when the user asks:
        # "What is this PDF about?"
        # "Give me a summary"
        # "What is the main topic?"

        return pages[:min(3, len(pages))]


    # -----------------------------------------
    # NORMAL QUESTION SEARCH
    # -----------------------------------------

    documents = []

    for page in pages:

        text = page["text"]

        documents.append(text)


    # Remove empty documents

    valid_documents = []

    valid_pages = []

    for page, text in zip(pages, documents):

        if text.strip():

            valid_documents.append(text)

            valid_pages.append(page)


    if not valid_documents:

        return []


    # -----------------------------------------
    # CREATE TF-IDF VECTORS
    # -----------------------------------------

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    document_vectors = vectorizer.fit_transform(
        valid_documents
    )


    # -----------------------------------------
    # CLEAN QUESTION
    # -----------------------------------------

    cleaned_question = clean_question(question)

    if not cleaned_question:

        cleaned_question = question


    question_vector = vectorizer.transform(
        [cleaned_question]
    )


    # -----------------------------------------
    # CALCULATE SIMILARITY
    # -----------------------------------------

    similarities = cosine_similarity(
        question_vector,
        document_vectors
    ).flatten()


    # -----------------------------------------
    # RANK RESULTS
    # -----------------------------------------

    ranked_indexes = similarities.argsort()[::-1]


    results = []

    for index in ranked_indexes[:top_k]:

        score = similarities[index]

        # Ignore completely unrelated pages

        if score > 0:

            results.append(
                {
                    "page": valid_pages[index]["page"],
                    "text": valid_pages[index]["text"],
                    "score": float(score)
                }
            )


    return results