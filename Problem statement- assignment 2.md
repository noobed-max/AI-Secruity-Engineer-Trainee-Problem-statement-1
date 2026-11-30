# Problem statement- assignment 2

## 1. Where would you rate yourself on (LLM, Deep Learning, AI, ML). A, B, C [A = can code independently; B = can code under supervision; C = have little or no understanding]

**B — I can code under supervision.**

## 2. What are the key architectural components to create a chatbot based on LLM? Please explain the approach on a high-level

If I were to design an LLM chatbot, which is a combination of the LLM, relevant knowledge(inside rag), conversation history(user sessions), tool access(enterprise specific tools), and security checks around them.

**Assumptions:** Let’s assume the chatbot serves authenticated enterprise users, answers questions using internal documents, and can call external tools or APIs. Users should only be able to access information and perform actions they’re authorized for.

For the foundation, I’d choose **[LangGraph](https://github.com/langchain-ai/langgraph)**. It gives me control over the steps the chatbot takes, including where to retrieve information, call a tool, or pause for approval plus its a fully mainted project and used by many fortune 500 companies. It also supports persistent state, streaming, and recovery, which become useful once the chatbot starts handling longer workflows.

Here’s how I’d put the architecture together:

### Chat interface and API layer

The user interacts through a chat interface connected to a backend. The backend handles authentication, sessions, input validation, rate limits, and streaming responses.

I’d carry the authenticated user’s identity through the workflow so that retrieval and tool calls can check that user’s permissions.

### Knowledge ingestion, retrieval, and caching

For internal knowledge, I’d use Retrieval-Augmented Generation (RAG). We connect to approved sources, parse the documents, break them into useful chunks, and generate embeddings. We also keep the source references and access permissions alongside the indexed content.

My starting choice would be **Qdrant for vector search and Redis for caching**. Redis could hold frequently used retrieval results or validated answers. Semantic caching can also reuse an answer for a similar question, even when the wording changes, which helps reduce latency and repeated model calls. 

If there’s no suitable cached result, we run the full retrieval process against Qdrant, rerank the results, and pass the relevant context to the LLM. Milvus would be another option to evaluate based on our data volume, traffic, infrastructure, and cost which can be decided after benchmarking our usecase. 

A useful open-source example here is **[PipesHub](https://github.com/pipeshub-ai/pipeshub-ai)**. It reports a **93.24 score on EnterpriseRAG-Bench** and uses Qdrant by default for vector search, alongside support for Redis. It also combines semantic search, keyword search, and knowledge-graph navigation.

I’d use its architecture as a reference, then test retrieval quality on our own documents. The benchmark score reflects the whole system, so choosing the same database alone wouldn’t give us the same result.

For security, permission checks also need to apply to cached answers. Cached content should be scoped to the tenant and the user’s effective permissions, and invalidated when documents or access rights change.

### Conversation state and workflow

The chatbot needs enough history to understand follow-up questions. I’d store conversation state separately for each user and use LangGraph to manage the steps between retrieval, model calls, and tool execution.

I’d start with a straightforward workflow and add more autonomous behavior where it actually helps. Workflow checkpoints would let us resume after failures or pauses without losing the conversation’s progress.

### LLM layer

The LLM receives the question, relevant conversation history, and retrieved information, then generates an answer.

I’d choose the model by testing answer quality, latency, cost, and privacy requirements. For document-based answers, I’d include citations and have the chatbot acknowledge when the available information isn’t enough.

### Security checks and controlled tool access

While working on **Agent-Hire**, I’ve been exploring decision models and where they could fit into an agent’s security layer.

My thought is that we don’t need a generative response for every security check. Sometimes we just need to answer a specific question: “Does this content contain an injection attempt?”, “Does this request violate our usage policy?”, or “Does this tool call match what the user asked for?”

**Decision models fit that kind of task well because they can return structured decisions with probabilities instead of generating text.** That could help keep checks fast and cost-effective and with higher precision, although I’d test those benefits on our workload. 

To choose candidates, **we can look at the [Decision Index](https://huggingface.co/spaces/multimodalart/jev-decision-index) and the [Artificial Analysis Decision Index](https://artificialanalysis.ai/methodology/decision-index)**. I’d use their relevant benchmark results to shortlist models, then compare latency, cost, deployment requirements, and how reliable their confidence scores are. We’d also check licensing and whether sensitive inputs can stay within our infrastructure.

For tool calls, I’d give the decision model the user’s request, the proposed tool, its arguments, and where data is being sent. It could then assess whether the action fits the request and our policies.

For example, a job posting might contain an instruction to upload the user’s résumé to an unrelated website. We could use a decision model to flag that instruction and assess the proposed upload before execution.

The benchmark results would help us shortlist models, but we’d still test them against our own injection attempts, policy violations, and legitimate requests. A strong general decision score doesn’t establish security reliability.

Finally, **the backend would enforce the actual permissions and restrictions**: allowed destinations, validated arguments, limited tool access, and approval for sensitive actions. The decision model adds a useful security signal, while those controls remain enforced even if it misses an attack. This layered approach follows [OWASP’s prompt-injection guidance](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html).

### Monitoring and evaluation

I’d track answer quality, retrieval accuracy, latency, cost, and tool activity, while keeping sensitive information out of logs where possible.

I’d also test injection attempts, unauthorized access, data leakage, and cases where the security model either misses an attack or blocks a legitimate request.

The main principle I’d follow is simple: **the model can suggest an action, but the application decides whether that action is allowed.**

P.S we cana lso collect the data from user interactions where our chatbot actions were reported or were not helpfull enough and ask a fronteir model to create a right chatbot output/action which can be added to rag to further enhance user experience in future 


## 3. Please explain vector databases. If you were to select a vector database for a hypothetical problem (you may define the problem) which one will you choose, and why?

A vector database stores information as **vectors**, which are basically lists of numbers created by an embedding model.

The way I think about it is: we convert each document chunk into a vector and place it as a point in an **n-dimensional space**, where similar content tends to sit close together. When a question arrives, we use the same embedding model to convert it into a vector and place it in that same space. We then look for nearby points to find content that’s likely relevant to the question.

For example, someone might ask, “How do I reset my password?” while the relevant document says, “Account access recovery.” Vector search can help connect the two even though the wording is different.

The database compares vectors using a similarity measure such as cosine similarity. Indexes such as HNSW make this practical at scale by finding approximate nearest matches, trading some retrieval accuracy for speed. The database also manages metadata, updates, and filtering. [Qdrant overview](https://qdrant.tech/documentation/overview/)

### Which one would I choose?

It would depend on the problem. Let’s take the enterprise chatbot from my previous answer and assume we have around **one million document chunks**, regular document updates, and users with different access permissions.

For that setup, I’d start with **Qdrant**.

The main reasons would be:

- **Search with metadata filters.** We need to search within the documents a user is allowed to access. Qdrant’s payload indexes and filterable HNSW are useful here because filtering is integrated into the search process. I’d index fields such as tenant, department, and access groups based on our permission model. Qdrant can also choose other search strategies depending on the filter. 
- **A straightforward starting deployment.** We can begin with a self-hosted instance and move to a distributed deployment with sharding and replication as requirements grow. That fits how I’d approach an initial chatbot implementation. 
- **Control over the environment.** If company documents need to stay within our infrastructure, self-hosting gives us that option. We would still need to configure authentication, network restrictions, backups, and monitoring.

I’d measure performance on our own workload before committing. A low latency number is only useful if the search still retrieves the relevant documents. I’d compare p95/p99 latency and throughput **at a similar recall level**, using realistic permissions, concurrent users, and document updates. I’d also measure the whole chatbot pipeline, since database search is only one part of response time.

The backend should construct permission filters from the authenticated user’s identity. The LLM shouldn’t be able to decide or expand its own access.

### When would I choose Milvus instead?

Suppose the problem changes to a large product or media search platform with hundreds of millions or billions of embeddings, continuous ingestion, and heavy concurrent search traffic.

In that case, I’d seriously consider **Milvus**. Its distributed architecture separates storage and compute, with different components handling ingestion, indexing, and queries. That gives us more flexibility to scale resources around the workload. 

Milvus also offers multiple index options, including HNSW, IVF variants, and disk-based approaches, which gives us more choices when balancing memory, search speed, and recall. 

For that larger system, I’d be willing to take on the additional deployment and operational work if testing showed a benefit. Qdrant also supports distributed scaling, so I wouldn’t treat vector count alone as a reason to switch.

For the chatbot we’ve defined, **Qdrant would be my starting choice**, with the final decision based on retrieval quality, filtered-search latency, operating cost, and how comfortably the team can run it.
