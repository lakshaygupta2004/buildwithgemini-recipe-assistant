# Copyright 2026 Google LLC
import json
import vertexai
from vertexai.preview import rag
from vertexai.preview.rag.utils import resources as rr

PROJECT_ID = "qwiklabs-gcp-02-38edf2234fc1"
LOCATION = "us-central1"
GCS_PATH = "gs://recipe-assistant-media-qwiklabs-gcp-02-38edf2234fc1/rag/pg49513.txt"

PARSING_PROMPT = (
    "Extract the individual useful facts, herbs, plants, and culinary/medicinal descriptions in this text. "
    "Ignore and omit all Gutenberg metadata, licence boilerplate, and index noise. "
    "Output clean, self-contained prose."
)

print(f"Initializing Vertex AI for project {PROJECT_ID} in {LOCATION}...")
vertexai.init(project=PROJECT_ID, location=LOCATION)

# 1. Switch region RAG managed DB to serverless mode
cfg = f"projects/{PROJECT_ID}/locations/{LOCATION}/ragEngineConfig"
print("Setting RAG engine config to Serverless mode...")
rag.update_rag_engine_config(
    rag_engine_config=rag.RagEngineConfig(
        name=cfg,
        rag_managed_db_config=rag.RagManagedDbConfig(mode=rr.Serverless()),
    )
)

# 2. Create the RAG Corpus
print("Creating RAG corpus...")
corpus = rag.create_corpus(
    display_name="herbal-recipes-corpus",
    embedding_model_config=rag.EmbeddingModelConfig(
        publisher_model="publishers/google/models/text-embedding-005"
    ),
)
print(f"Created RAG Corpus: {corpus.name}")

# 3. Import + Parse + Chunk + Embed
print(f"Importing files from {GCS_PATH} into corpus...")
resp = rag.import_files(
    corpus_name=corpus.name,
    paths=[GCS_PATH],
    transformation_config=rag.TransformationConfig(
        chunking_config=rag.ChunkingConfig(chunk_size=512, chunk_overlap=100)
    ),
    llm_parser=rag.LlmParserConfig(
        model_name="gemini-2.5-flash",
        custom_parsing_prompt=PARSING_PROMPT,
    ),
)
print(f"Import completed. Files imported: {resp.imported_rag_files_count}")

# Save corpus details for the application
with open("corpus_info.json", "w") as f:
    json.dump({"corpus_name": corpus.name, "gcs_path": GCS_PATH}, f, indent=2)

print("Saved corpus info to corpus_info.json")
