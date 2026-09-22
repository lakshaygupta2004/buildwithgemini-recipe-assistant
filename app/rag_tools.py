# Copyright 2026 Google LLC
import os
import re
import google.auth
import google.auth.transport.requests
import requests

PROJECT_ID = "qwiklabs-gcp-02-38edf2234fc1"
DATASTORE_ID = "herbal-datastore"
LOCAL_CORPUS_FILE = "data/pg49513.txt"


def local_herbal_search(query: str, max_results: int = 4) -> str:
    """Search data/pg49513.txt directly for relevant passages matching the query terms."""
    if not os.path.exists(LOCAL_CORPUS_FILE):
        return f"Corpus file {LOCAL_CORPUS_FILE} not found."

    with open(LOCAL_CORPUS_FILE, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()

    sections = [s.strip() for s in text.split("\n\n") if len(s.strip()) > 80]
    terms = [t.lower() for t in re.findall(r"\w+", query) if len(t) > 2]
    if not terms:
        terms = [query.lower()]

    matches = []
    for s in sections:
        score = sum(s.lower().count(term) for term in terms)
        if score > 0:
            matches.append((score, s))

    matches.sort(key=lambda x: x[0], reverse=True)
    top_matches = matches[:max_results]

    if not top_matches:
        return f"No relevant passages found in The Complete Herbal for '{query}'."

    passages = []
    for i, (score, passage) in enumerate(top_matches, 1):
        clean_passage = " ".join(passage.split())
        passages.append(f"Passage {i}:\n{clean_passage}")

    return f"🌿 Passages from The Complete Herbal for '{query}':\n\n" + "\n\n---\n\n".join(passages)


def consult_herbal_corpus(query: str) -> str:
    """Search The Complete Herbal reference corpus for details on herbs, plants, remedies, and spices.

    Args:
        query: What to look up (e.g. 'mint', 'basil', 'thyme', 'remedy for cough', 'rosemary').

    Returns:
        Matched passages from The Complete Herbal corpus.
    """
    try:
        credentials, _ = google.auth.default()
        credentials.refresh(google.auth.transport.requests.Request())
        token = credentials.token

        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

        url = (
            f"https://discoveryengine.googleapis.com/v1/projects/{PROJECT_ID}/locations/global/collections/"
            f"default_collection/dataStores/{DATASTORE_ID}/servingConfigs/default_search:search"
        )
        body = {
            "query": query,
            "pageSize": 5,
        }

        r = requests.post(url, headers=headers, json=body, timeout=8)
        if r.status_code == 200:
            res = r.json()
            results = res.get("results", [])
            snippets = []
            for i, item in enumerate(results, 1):
                doc = item.get("document", {})
                derived = doc.get("derivedStructData", {})
                snip_list = derived.get("snippets", [])
                if snip_list:
                    snip_text = snip_list[0].get("snippet", "").replace("<b>", "").replace("</b>", "")
                    if snip_text.strip():
                        snippets.append(f"Passage {i}:\n{snip_text.strip()}")

            if snippets:
                return f"🌿 Passages from The Complete Herbal for '{query}':\n\n" + "\n\n---\n\n".join(snippets)

    except Exception:
        pass

    # Fallback to direct corpus search over data/pg49513.txt
    return local_herbal_search(query)
