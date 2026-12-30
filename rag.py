import os
import agentplatform
from dotenv import load_dotenv
from agentplatform._genai import types as a_types
from google.genai import types as g_types

load_dotenv("agent/.env")

PROJECT_ID = "adk-memory-517717" 
LOCATION = "asia-east1" # same as storage/bucket region
GCS_PATHS = [
    "gs://bkt-gcp-rag/income_tax_act_and_rules/Income-tax-Act-2025.txt",
    "gs://bkt-gcp-rag/income_tax_act_and_rules/Income-tax-Rules-2026.txt",
]
CORPUS = os.getenv("CORPUS")
PARTIAL_FAILURES_SINK = os.environ.get("RAG_PARTIAL_FAILURES_SINK", "")

# 1. Initiate Vertex AI
client = agentplatform.Client(project=PROJECT_ID, location=LOCATION)

# 2. Create a RAG Corpus (uses managed vector store by default)
def create_corpus():
    corpus = client.rag.create_corpus(
        rag_corpus=a_types.RagCorpus(
            display_name="corpus-gcp-rag",
        )
    )
    print(f"Corpus created: {corpus.name}")
    return corpus
# rag_corpus = create_corpus()

# 3. Import & chunk documents from cloude storage
def import_files():
    files = client.rag.import_files(
        name=CORPUS,
        import_config=a_types.ImportRagFilesConfig(
            gcs_source=g_types.GcsSource(
                uris=GCS_PATHS
            ),
            partial_failure_gcs_sink=g_types.GcsDestination(
                output_uri_prefix=PARTIAL_FAILURES_SINK
            ),
            rag_file_transformation_config=a_types.RagFileTransformationConfig(
                rag_file_chunking_config=a_types.RagFileChunkingConfig(
                    chunk_size=512,
                    chunk_overlap=100
                )
            ),
        ),
    )
    print(
        "RAG import results: "
        f"imported={files.imported_rag_files_count}, "
        f"failed={files.failed_rag_files_count}, "
        f"skipped={files.skipped_rag_files_count}"
    )
    if files.failed_rag_files_count:
        failure_details = (
            files.partial_failures_gcs_path
            or files.partial_failures_bigquery_table
        )
        if failure_details:
            print(f"Per-file failure details: {failure_details}")
        else:
            print(
                "Per-file failure details were not saved. Set "
                "RAG_PARTIAL_FAILURES_SINK in agent/.env to a GCS object in a "
                "different bucket (gs://bucket/path/failures.ndjson) or "
                "BigQuery table (bq://project.dataset.table), then rerun the import."
            )
    return files
# import_files()

# 4. Direct retrieval test (useful for debugging top-k chunks)
def retrieve_tax_chunks(query: str):
    """Use this to retrieve tax releted details chunks from vector db.
    
    Args:
        query: str (user query to retrieve)

    """
    print(f"====> [Tool Called] retrieve_tax_chunks({query})")
    chunks = client.rag.retrieve_contexts(
        vertex_rag_store=g_types.VertexRagStore(
            rag_resources=[g_types.VertexRagStoreRagResource(rag_corpus=CORPUS)],
        ),
        query=a_types.RagQuery(
            text=query,
            rag_retrieval_config=g_types.RagRetrievalConfig(
                top_k=3,
                filter=g_types.RagRetrievalConfigFilter(
                    vector_distance_threshold=0.5
                )
            )
        )
    )
    return chunks
# retrieve_tax_chunks("suggest title for the document")

# 5. Wire RAG directly into Gemini as grounding Tool
rag_retrieval_tool = g_types.Tool(
    retrieval=g_types.Retrieval(
        vertex_rag_store=g_types.VertexRagStore(
            rag_resources=[g_types.VertexRagStoreRagResource(rag_corpus=CORPUS)],
            similarity_top_k=3,
            vector_distance_threshold=0.5
        )
    )
)
