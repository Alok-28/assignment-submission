# Assignment 3 – A project I'm proud of

**Link:** https://github.com/Alok-28/NyayaLens

NyayaLens takes a plain-language account of an incident, finds the applicable sections of India's new criminal code (BNS) with their old IPC numbers and verified punishment and bail details, and drafts both the prosecution's and the defence's arguments from those sections only.

## Why it's hard

1. **The law changed underneath it.** On 1 July 2024 the BNS replaced the IPC and renumbered almost every offence, but incidents before that date are still tried under the IPC, so every answer depends on the incident date and a two-way mapping that also handles sections with no equivalent or never brought into force (BNS 106(2)).
2. **An invented section is worse than no answer in law.** The LLM may cite only retrieved sections: loose or old-numbered citations are matched and corrected, anything else is stripped with a confidence penalty, and punishment and bail come from a verified dataset, never from the model.
3. **Messy input, production constraints.** Retrieval has to work on informal narratives, so it fuses Pinecone vector search, keyword matching and sections named in the text, falls back to keywords on a 5-second timeout, and keeps running when Redis, Pinecone or Postgres are down, with rate limiting and CI tests around it.
