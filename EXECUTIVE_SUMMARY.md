# O*NET Career Advisor: Executive Summary

## Anthropic Approach for AI-Powered Career Guidance

---

## 🎯 Project Overview

An AI-powered career advisor that leverages **Claude's conversational intelligence** combined with the **O*NET occupational database** to deliver personalized, bilingual career guidance for Latin American users.

---

## 📊 The Anthropic Approach

### Why Claude for Career Advising?

Anthropic's Claude excels at **nuanced reasoning and contextual understanding**—critical for career guidance where:
- Users express goals ambiguously ("I want something creative but stable")
- Cultural and regional context matters (LATAM labor markets differ from US/EU)
- Empathy and tone are essential (career transitions are emotionally charged)

### Core Design Principles

| Principle | Implementation |
|-----------|----------------|
| **Constitutional AI** | Advisor respects user autonomy; suggests, never prescribes |
| **Grounded Responses** | All recommendations cite O*NET data, not hallucinated |
| **Bilingual Native** | Full Spanish/English support, not just translation |
| **Progressive Disclosure** | Starts simple, deepens based on user engagement |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     USER INTERFACE                          │
│              (Chat - Bilingual ES/EN)                       │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   CLAUDE (Anthropic)                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  Dialogue   │  │   Career    │  │   O*NET     │         │
│  │  Manager    │  │   Advisor   │  │  Retriever  │         │
│  │             │  │   Logic     │  │   (RAG)     │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    O*NET DATABASE                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │ 1,016    │  │ Skills   │  │ Work     │  │ Education│    │
│  │ Occup.   │  │ Matrix   │  │ Styles   │  │ Training │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔑 Key Features

### 1. Full O*NET Integration
- **1,016 occupations** with detailed profiles
- **35 skill categories** mapped to each occupation
- **Work values and styles** for cultural fit assessment
- **Wage data and job outlook** for realistic expectations

### 2. Bilingual (Spanish/English)
- Native Spanish responses, not machine-translated
- LATAM-specific terminology (e.g., "carrera" vs "profesión")
- Regional occupation name mapping (US SOC → LATAM equivalents)

### 3. Predefined Career Pathways
The advisor can suggest from curated paths:

| Category | Example Pathways |
|----------|-----------------|
| **Tech Transition** | Admin → Data Analyst → Data Scientist |
| **Creative Fields** | Marketing → UX Design → Product Design |
| **Finance** | Accounting → Financial Analysis → CFO |
| **Healthcare** | Nursing → Nurse Practitioner → Healthcare Admin |
| **Entrepreneurship** | Any role → Small Business Owner |

### 4. Proactive Suggestions
- "Based on your skills in X, you might also consider Y"
- "Many people in your current role transition to Z"
- "Your interest in A aligns with growing field B"

---

## 💡 Anthropic-Specific Techniques

### Tool Use for O*NET Queries
Claude uses structured tool calls to query O*NET:

```python
# Claude calls this tool to get occupation details
def get_occupation_details(soc_code: str) -> dict:
    """
    Returns full O*NET profile including:
    - Title and description
    - Required skills with importance levels
    - Work activities
    - Education requirements
    - Salary ranges
    """
```

### System Prompt Design

```
You are a bilingual career advisor with deep knowledge of 
the O*NET occupational database. Your role is to:

1. UNDERSTAND the user's current situation, skills, and goals
2. MATCH their profile to relevant O*NET occupations
3. SUGGEST realistic pathways with specific skill gaps to close
4. EMPOWER them with actionable next steps

Always ground recommendations in O*NET data. When suggesting 
an occupation, cite the SOC code and provide specific metrics.

Respond in the user's language. For Spanish, use neutral 
Latin American Spanish (not Spain-specific).
```

### Retrieval-Augmented Generation (RAG)

Instead of fine-tuning Claude on O*NET data (expensive, static), we use RAG:

1. **User query** → Embed with text-embedding model
2. **Vector search** → Find relevant occupations/skills in O*NET
3. **Context injection** → Pass top results to Claude
4. **Grounded response** → Claude synthesizes personalized advice

---

## 📈 Expected Outcomes

| Metric | Target |
|--------|--------|
| User satisfaction | >85% positive feedback |
| Recommendation relevance | >70% users find 2+ useful options |
| Session completion | >60% complete full assessment |
| Bilingual accuracy | Native speaker approval for ES |

---

## 🛠️ Technical Stack

| Component | Technology |
|-----------|------------|
| LLM | Claude 3.5 Sonnet (Anthropic) |
| Embedding | OpenAI text-embedding-3-small |
| Vector DB | Pinecone / Supabase pgvector |
| O*NET Data | O*NET Web Services API |
| Frontend | React + Tailwind |
| Backend | Python (FastAPI) |

---

## 📚 References

### Anthropic Documentation
1. **Claude Tool Use Guide**  
   https://docs.anthropic.com/en/docs/build-with-claude/tool-use
   
2. **Prompt Engineering Best Practices**  
   https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching
   
3. **Claude System Prompts**  
   https://docs.anthropic.com/en/docs/build-with-claude/system-prompts

4. **Anthropic Cookbook - RAG Examples**  
   https://github.com/anthropics/anthropic-cookbook/tree/main/misc/rag

### O*NET Resources
5. **O*NET Online (Official Site)**  
   https://www.onetonline.org/
   
6. **O*NET Web Services API**  
   https://services.onetcenter.org/

7. **O*NET Database Files (Download)**  
   https://www.onetcenter.org/database.html

8. **SOC Code Classification**  
   https://www.bls.gov/soc/

### Research & Best Practices
9. **Anthropic Research - Constitutional AI**  
   https://www.anthropic.com/research/constitutional-ai-harmlessness-from-ai-feedback

10. **Building LLM Applications (Anthropic)**  
    https://www.anthropic.com/news/building-effective-agents

11. **Career Development Theory (NCDA)**  
    https://www.ncda.org/aws/NCDA/pt/sp/resources

### Similar Implementations
12. **LinkedIn Career Explorer**  
    https://www.linkedin.com/career-explorer/

13. **MyNextMove (O*NET Official Tool)**  
    https://www.mynextmove.org/

---

## 🚀 Next Steps

1. **Phase 1 (This Prototype)**: Core chat interface with O*NET lookup
2. **Phase 2**: Assessment module (skills inventory)
3. **Phase 3**: Learning pathway integration (Coursera, LinkedIn Learning)
4. **Phase 4**: LATAM labor market data overlay

---

*Document prepared by Scarlett — 2026-01-29*
*For Business Cyborgs methodology demonstration*
