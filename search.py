import json
import re
import numpy as np
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from section_retriever import get_relevant_sections

# Stop words
STOP_WORDS = {
    'how', 'to', 'is', 'are', 'the', 'a', 'an', 'of', 'for', 'in', 
    'on', 'at', 'with', 'without', 'by', 'from', 'up', 'down', 
    'off', 'over', 'under', 'above', 'below', 'between', 'among',
    'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her',
    'us', 'them', 'my', 'your', 'his', 'her', 'our', 'their',
    'do', 'does', 'did', 'have', 'has', 'had', 'can', 'will', 'would',
    'should', 'could', 'may', 'might', 'must','what'
}

def preprocess_for_bm25(text):
    """Clean and tokenize text with stop word removal (for BM25)"""
    tokens = re.findall(r'\b\w+\b', text.lower())
    return [token for token in tokens if token not in STOP_WORDS]

def preprocess_for_tfidf(text):
    """Clean and tokenize text WITHOUT stop word removal (for TF-IDF)"""
    tokens = re.findall(r'\b\w+\b', text.lower())
    return tokens  

class ImprovedSearch:
    def __init__(self, docs_path="data/metadata.json"):
        with open(docs_path, "r", encoding="utf-8") as f:
            self.docs = json.load(f)
        
        print(f"Loaded {len(self.docs)} documents")
        
        
        self.corpus = []
        self.raw_corpus = []

        for doc in self.docs:

            search_text = (
                f"{doc['title']} "
                f"{doc['title']} "
                f"{doc['title']} "
                f"{doc['title']} "
                f"{doc['title']} "
                f"{' '.join(doc['headings'])} "
                f"{' '.join(doc['headings'])} "
                f"{' '.join(doc['headings'])} "
                f"{doc['description']} "
                f"{doc['description']} "
                f"{doc['filename']}"
            )

            self.raw_corpus.append(search_text)
        
        for doc in self.docs:

            filename_tokens = preprocess_for_bm25(
                doc["filename"]
            )

            title_tokens = preprocess_for_bm25(
                doc["title"]
            )

            description_tokens = preprocess_for_bm25(
                doc["description"]
            )

            heading_tokens = preprocess_for_bm25(
                " ".join(doc["headings"])
            )

            weighted_corpus = (
                title_tokens * 5
                + heading_tokens * 3
                + description_tokens * 2
                + filename_tokens
            )

            self.corpus.append(weighted_corpus)
        
        # Initialize BM25
        self.bm25 = BM25Okapi(self.corpus)
        
        # Initialize TF-IDF for hybrid search
        # Use a different tokenizer for TF-IDF that keeps all words
        # Suppress the warning by not using custom tokenizer
        self.tfidf_vectorizer = TfidfVectorizer(
            lowercase=True,
            token_pattern=r'\b\w+\b',  # Use default token pattern
            stop_words='english'  # Let sklearn handle stop words
        )
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(self.raw_corpus)
    
    def search(self, query, top_k=3, hybrid=True):
        """Search for relevant documents"""
        # Preprocess query for BM25
        query_tokens = preprocess_for_bm25(query)
        
        # If query has no meaningful tokens after preprocessing, return empty results
        if not query_tokens:
            return []
        
        # BM25 score
        bm25_scores = self.bm25.get_scores(query_tokens)
        
        if hybrid:
            # TF-IDF score
            query_vector = self.tfidf_vectorizer.transform([query])
            tfidf_scores = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
            
            # Combine scores (60% BM25, 40% TF-IDF)
            combined_scores = (0.6 * bm25_scores) + (0.4 * tfidf_scores)
        else:
            combined_scores = bm25_scores
        
        # Get top indices
        top_indices = np.argsort(combined_scores)[::-1][:top_k]
        threshold=0.1
        best_score=combined_scores[top_indices[0]]

        if best_score<threshold:
            return []
        
        results = []
        for idx in top_indices:
            results.append({
                "filename": self.docs[idx]["filename"],
                "title": self.docs[idx]["title"],
                "description":self.docs[idx]["description"],
                "score": combined_scores[idx],
                "bm25_score": bm25_scores[idx],
                "tfidf_score": tfidf_scores[idx] if hybrid else None,
                "index": idx
            })
        
        return results
    
    def print_results(self, results):

        if not results:
            print("No results found.")
            return

        for i, result in enumerate(results, 1):

            print(f"\n{i}. {result['title']}")
            print(f"   File: {result['filename']}")
            print(f"   Score: {result['score']:.4f}")
            print(f"   BM25: {result['bm25_score']:.4f}")

            if result['tfidf_score'] is not None:
                print(f"   TF-IDF: {result['tfidf_score']:.4f}")

            print("-" * 50)
# Test the improved search
if __name__ == "__main__":

    searcher = ImprovedSearch()

    user_query = input(
        "Enter your query: "
    )

    file_results = searcher.search(
        user_query,
        top_k=2
    )

    filenames = [
        result["filename"]
        for result in file_results
    ]

    print("\n")
    print("=" * 70)
    print("SELECTED FILES")
    print("=" * 70)

    for file in filenames:
        print(file)

    section_results = get_relevant_sections(
        user_query,
        filenames,
        top_k=3
    )

    print("\n")
    print("=" * 70)
    print("TOP SECTIONS")
    print("=" * 70)

    for section in section_results:

        print("\n")
        print(
            f"SECTION: {section['section_title']}"
        )

        print(
            f"SCORE: {section['score']:.4f}"
        )

        print("-" * 50)

        print(
            section["content"][:300]
        )