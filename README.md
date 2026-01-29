# O*NET Career Advisor 🎯

An AI-powered bilingual career advisor using **Claude (Anthropic)** + **O*NET occupational database**.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Keys

```bash
# Anthropic API Key (required)
export ANTHROPIC_API_KEY="your-key-here"

# O*NET API Credentials (free at https://services.onetcenter.org/)
export ONET_USERNAME="your-username"
export ONET_PASSWORD="your-password"
```

### 3. Run the Advisor

```bash
# Interactive mode
python career_advisor.py

# Demo mode
python career_advisor.py --demo
```

## Features

- 🌎 **Bilingual** - Native Spanish/English support
- 📊 **O*NET Integrated** - 1,016 occupations with full data
- 🛠️ **Tool Use** - Claude dynamically queries O*NET
- 🎯 **Predefined Pathways** - Curated career transitions
- 💬 **Conversational** - Natural dialogue, not rigid forms

## Architecture

```
User → Claude → O*NET Tools → Grounded Response
```

Claude uses tool calls to:
1. Search occupations by keyword
2. Get full occupation details (skills, education, outlook)
3. Find related occupations (career pathways)
4. Compare occupations (identify skill gaps)

## Example Conversation

```
👤 Tú: Soy contador y quiero transicionar a tecnología

🤖 Advisor: ¡Interesante! Como contador, tienes habilidades valiosas 
que se transfieren bien a roles tech. Déjame buscar opciones...

[Searches O*NET for "financial analyst", "data analyst", "business analyst"]

Basado en tu experiencia, te sugiero considerar:

1. **Data Analyst (15-2041.01)** - Aprovechas tu experiencia con números
   - Perspectiva laboral: +23% crecimiento
   - Habilidades a desarrollar: SQL, Python, Tableau

2. **Financial Analyst (13-2051.00)** - Transición natural
   - Ya tienes la base de conocimientos financieros
   - Agrega: modelaje financiero, Excel avanzado

3. **Business Analyst (13-1111.00)** - Puente entre negocio y tech
   - Usa tu conocimiento de procesos empresariales
   - Agrega: diagramas de flujo, JIRA, documentación técnica

¿Cuál de estas opciones te interesa explorar más?
```

## Project Structure

```
onet-career-advisor/
├── EXECUTIVE_SUMMARY.md   # Anthropic approach documentation
├── README.md              # This file
├── requirements.txt       # Python dependencies
└── career_advisor.py      # Main application
```

## Get O*NET API Access

1. Go to https://services.onetcenter.org/
2. Register for free developer account
3. Get your username and password
4. Export as environment variables

## References

- [O*NET Online](https://www.onetonline.org/)
- [Anthropic Tool Use](https://docs.anthropic.com/en/docs/build-with-claude/tool-use)
- [Claude System Prompts](https://docs.anthropic.com/en/docs/build-with-claude/system-prompts)

---

*Built with ❤️ by Business Cyborgs*
