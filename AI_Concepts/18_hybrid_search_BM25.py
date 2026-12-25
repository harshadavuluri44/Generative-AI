'''

Before hybrid search, we need to understand two different retrieval techniques.


A. Vector Search (Semantic Search)

B. BM25 (Keyword-based Search)

    BM25 stands for Best Matching 25.

    Unlike vector search, BM25 doesn't use embeddings or cosine similarity.

    It is a lexical (keyword-based) ranking algorithm.



    BM25 will likely rank Document X highly, which has/ because it contains the import keywords present in QUERY.




C. Hybrid Search

    = Vector Search + BM25


    Get Docs from both Vector Search and BM25 techniques
    -> Score Fusion (e.g Reciprocal Rank Fusion) = Combine ranking/scores
    -> Final top K docs.


----------------------------------------------------------------------------------------------------------------------------------------------------


* Hybrid Search + RRF: Find a better collection of documents
* Reranking: Identify the best documents from that collection.

    Sometimes Vector search can give bad rank to best relevant doc, then we should apply reranking



Cross-Encoder model for Reranking





'''