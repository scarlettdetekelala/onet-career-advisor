"""
O*NET Career Advisor - Streamlit Web Interface
==============================================

A web-based UI for the career advisor prototype.
Users provide their own API keys.

Run with: streamlit run app_streamlit.py
"""

import os
import json
import requests
import streamlit as st
from typing import List, Dict, Any
from dataclasses import dataclass

# ============================================================================
# Page Configuration
# ============================================================================

st.set_page_config(
    page_title="O*NET Career Advisor",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# Predefined Career Pathways
# ============================================================================

CAREER_PATHWAYS = {
    "tech_transition": {
        "name": "Technology Transition",
        "name_es": "Transición a Tecnología",
        "paths": [
            {
                "from": "Administrative Assistant",
                "to": ["Data Entry Specialist", "Junior Data Analyst", "Business Analyst"],
                "skills_to_develop": ["SQL", "Excel Advanced", "Data Visualization"]
            },
            {
                "from": "Customer Service Representative",
                "to": ["Technical Support", "QA Tester", "Product Support Specialist"],
                "skills_to_develop": ["Technical Documentation", "Troubleshooting", "JIRA"]
            },
            {
                "from": "Marketing Coordinator",
                "to": ["Digital Marketing Specialist", "Marketing Analyst", "Growth Marketer"],
                "skills_to_develop": ["Google Analytics", "SQL", "A/B Testing"]
            }
        ]
    },
    "creative_fields": {
        "name": "Creative & Design",
        "name_es": "Creatividad y Diseño",
        "paths": [
            {
                "from": "Graphic Designer",
                "to": ["UX Designer", "Product Designer", "Design Lead"],
                "skills_to_develop": ["User Research", "Prototyping", "Design Systems"]
            },
            {
                "from": "Content Writer",
                "to": ["UX Writer", "Content Strategist", "Product Marketing Manager"],
                "skills_to_develop": ["UX Principles", "A/B Testing", "SEO"]
            }
        ]
    },
    "finance_career": {
        "name": "Finance & Accounting",
        "name_es": "Finanzas y Contabilidad",
        "paths": [
            {
                "from": "Bookkeeper",
                "to": ["Staff Accountant", "Senior Accountant", "Controller"],
                "skills_to_develop": ["Advanced Accounting", "ERP Systems", "Financial Analysis"]
            },
            {
                "from": "Financial Analyst",
                "to": ["Senior Financial Analyst", "FP&A Manager", "CFO"],
                "skills_to_develop": ["Financial Modeling", "Strategic Planning", "Leadership"]
            }
        ]
    },
    "healthcare_path": {
        "name": "Healthcare",
        "name_es": "Salud",
        "paths": [
            {
                "from": "Medical Assistant",
                "to": ["LPN", "RN", "Nurse Practitioner"],
                "skills_to_develop": ["Clinical Skills", "Patient Care", "Medical Terminology"]
            },
            {
                "from": "Healthcare Administrator",
                "to": ["Department Manager", "Director of Operations", "Chief Operating Officer"],
                "skills_to_develop": ["Healthcare Regulations", "Budget Management", "Strategic Planning"]
            }
        ]
    },
    "entrepreneurship": {
        "name": "Entrepreneurship",
        "name_es": "Emprendimiento",
        "paths": [
            {
                "from": "Any Professional Role",
                "to": ["Freelancer/Consultant", "Small Business Owner", "Startup Founder"],
                "skills_to_develop": ["Business Planning", "Sales", "Financial Management", "Marketing"]
            }
        ]
    }
}

# ============================================================================
# O*NET API Client
# ============================================================================

class OnetClient:
    """Client for O*NET Web Services API"""
    
    def __init__(self, username: str, password: str):
        self.auth = (username, password) if username and password else None
        self.base_url = "https://services.onetcenter.org/ws"
        self.headers = {"Accept": "application/json"}
    
    def _request(self, endpoint: str, params: dict = None) -> dict:
        """Make authenticated request to O*NET API"""
        url = f"{self.base_url}/{endpoint}"
        try:
            response = requests.get(
                url, 
                auth=self.auth, 
                headers=self.headers,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": str(e)}
    
    def search_occupations(self, keyword: str, limit: int = 10) -> List[Dict]:
        """Search occupations by keyword"""
        data = self._request("online/search", {"keyword": keyword, "end": limit})
        return data.get("occupation", [])
    
    def get_occupation(self, soc_code: str) -> Dict:
        """Get full details for an occupation by SOC code"""
        return self._request(f"online/occupations/{soc_code}")
    
    def get_occupation_skills(self, soc_code: str) -> List[Dict]:
        """Get skills required for an occupation"""
        data = self._request(f"online/occupations/{soc_code}/summary/skills")
        return data.get("element", [])
    
    def get_occupation_knowledge(self, soc_code: str) -> List[Dict]:
        """Get knowledge areas for an occupation"""
        data = self._request(f"online/occupations/{soc_code}/summary/knowledge")
        return data.get("element", [])
    
    def get_related_occupations(self, soc_code: str) -> List[Dict]:
        """Get related occupations"""
        data = self._request(f"online/occupations/{soc_code}/related")
        return data.get("occupation", [])

# ============================================================================
# Career Advisor with Claude
# ============================================================================

class CareerAdvisor:
    """AI-powered career advisor using Claude + O*NET data."""
    
    def __init__(self, anthropic_key: str, onet_user: str, onet_pass: str):
        from anthropic import Anthropic
        self.client = Anthropic(api_key=anthropic_key)
        self.onet = OnetClient(onet_user, onet_pass)
        self.conversation_history = []
        self.language = "es"
        
        self.tools = [
            {
                "name": "search_occupations",
                "description": "Search for occupations in the O*NET database by keyword. Returns a list of matching occupations with SOC codes.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "keyword": {"type": "string", "description": "Search term (occupation name, skill, or industry)"},
                        "limit": {"type": "integer", "description": "Maximum results to return", "default": 10}
                    },
                    "required": ["keyword"]
                }
            },
            {
                "name": "get_occupation_details",
                "description": "Get detailed information about a specific occupation including skills, education, and outlook.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "soc_code": {"type": "string", "description": "The O*NET SOC code (e.g., '15-1252.00')"}
                    },
                    "required": ["soc_code"]
                }
            },
            {
                "name": "get_career_pathways",
                "description": "Get predefined career transition pathways from a current role to advanced positions.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "category": {
                            "type": "string",
                            "enum": ["tech_transition", "creative_fields", "finance_career", "healthcare_path", "entrepreneurship"],
                            "description": "Career pathway category"
                        }
                    },
                    "required": ["category"]
                }
            },
            {
                "name": "get_related_occupations",
                "description": "Find occupations related to a given occupation - useful for exploring career transitions.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "soc_code": {"type": "string", "description": "The O*NET SOC code of the base occupation"}
                    },
                    "required": ["soc_code"]
                }
            },
            {
                "name": "compare_occupations",
                "description": "Compare skills and requirements between two occupations to identify gaps.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "current_soc": {"type": "string", "description": "SOC code of current occupation"},
                        "target_soc": {"type": "string", "description": "SOC code of target occupation"}
                    },
                    "required": ["current_soc", "target_soc"]
                }
            }
        ]
    
    def _get_system_prompt(self) -> str:
        if self.language == "es":
            return """Eres un asesor de carrera profesional bilingüe con acceso completo a la base de datos O*NET de ocupaciones. Tu rol es:

1. **ENTENDER** la situación actual del usuario, sus habilidades e intereses
2. **EXPLORAR** opciones usando las herramientas de O*NET disponibles  
3. **RECOMENDAR** caminos de carrera realistas con pasos concretos
4. **EMPODERAR** al usuario con información basada en datos

## Reglas Importantes:

- **Siempre usa las herramientas** para buscar información en O*NET antes de hacer recomendaciones
- **Cita los códigos SOC** cuando menciones ocupaciones específicas
- **Sé realista** sobre requisitos de educación, tiempo de transición y salarios
- **Responde en español** usando terminología neutral latinoamericana
- **Sugiere proactivamente** alternativas cuando veas oportunidades

## Formato de Respuestas:

- Usa lenguaje conversacional y empático
- Incluye datos específicos de O*NET
- Ofrece 2-3 opciones cuando sea apropiado
- Termina con una pregunta o sugerencia de siguiente paso"""
        else:
            return """You are a professional bilingual career advisor with full access to the O*NET occupational database. Your role is to:

1. **UNDERSTAND** the user's current situation, skills, and interests
2. **EXPLORE** options using the available O*NET tools
3. **RECOMMEND** realistic career paths with concrete steps
4. **EMPOWER** the user with data-driven information

## Important Rules:

- **Always use the tools** to search O*NET before making recommendations
- **Cite SOC codes** when mentioning specific occupations
- **Be realistic** about education requirements, transition time, and salaries
- **Respond in English** unless the user writes in Spanish
- **Proactively suggest** alternatives when you see opportunities

## Response Format:

- Use conversational, empathetic language
- Include specific O*NET data
- Offer 2-3 options when appropriate
- End with a question or suggested next step"""
    
    def _process_tool_call(self, tool_name: str, tool_input: dict) -> str:
        if tool_name == "search_occupations":
            results = self.onet.search_occupations(tool_input["keyword"], tool_input.get("limit", 10))
            if results:
                formatted = [f"- {occ.get('title', 'N/A')} (SOC: {occ.get('code', 'N/A')})" for occ in results[:10]]
                return "Found occupations:\n" + "\n".join(formatted)
            return "No occupations found for that search term."
        
        elif tool_name == "get_occupation_details":
            soc_code = tool_input["soc_code"]
            occ = self.onet.get_occupation(soc_code)
            skills = self.onet.get_occupation_skills(soc_code)
            knowledge = self.onet.get_occupation_knowledge(soc_code)
            
            result = {
                "title": occ.get("title", "Unknown"),
                "code": soc_code,
                "description": occ.get("description", "No description available"),
                "top_skills": [{"name": s.get("name"), "importance": s.get("score", {}).get("value", "N/A")} for s in skills[:5]] if skills else [],
                "top_knowledge": [{"name": k.get("name"), "importance": k.get("score", {}).get("value", "N/A")} for k in knowledge[:5]] if knowledge else []
            }
            return json.dumps(result, indent=2)
        
        elif tool_name == "get_career_pathways":
            category = tool_input["category"]
            pathway = CAREER_PATHWAYS.get(category, {})
            if pathway:
                name = pathway.get("name_es" if self.language == "es" else "name")
                paths_info = [{"from": p["from"], "progression": " → ".join(p["to"]), "skills_needed": p["skills_to_develop"]} for p in pathway.get("paths", [])]
                return json.dumps({"category": name, "paths": paths_info}, indent=2)
            return "Career pathway category not found."
        
        elif tool_name == "get_related_occupations":
            related = self.onet.get_related_occupations(tool_input["soc_code"])
            if related:
                formatted = [f"- {occ.get('title', 'N/A')} (SOC: {occ.get('code', 'N/A')})" for occ in related[:10]]
                return "Related occupations:\n" + "\n".join(formatted)
            return "No related occupations found."
        
        elif tool_name == "compare_occupations":
            current_skills = self.onet.get_occupation_skills(tool_input["current_soc"])
            target_skills = self.onet.get_occupation_skills(tool_input["target_soc"])
            
            current_set = {s.get("name"): s.get("score", {}).get("value", 0) for s in current_skills}
            target_set = {s.get("name"): s.get("score", {}).get("value", 0) for s in target_skills}
            
            gaps = []
            for skill, importance in target_set.items():
                current_level = current_set.get(skill, 0)
                if importance > current_level:
                    gaps.append({"skill": skill, "gap": importance - current_level})
            gaps.sort(key=lambda x: x["gap"], reverse=True)
            
            return json.dumps({"skill_gaps": gaps[:10], "shared_skills": [s for s in current_set if s in target_set][:5]}, indent=2)
        
        return "Tool not recognized."
    
    def chat(self, user_message: str) -> str:
        # Language detection
        if len(self.conversation_history) < 2:
            spanish_words = ["hola", "qué", "cómo", "trabajo", "carrera", "quiero", "busco", "soy"]
            self.language = "es" if sum(1 for w in spanish_words if w in user_message.lower()) >= 2 else "en"
        
        self.conversation_history.append({"role": "user", "content": user_message})
        
        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            system=self._get_system_prompt(),
            tools=self.tools,
            messages=self.conversation_history
        )
        
        # Process tool calls
        while response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_result = self._process_tool_call(block.name, block.input)
                    tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": tool_result})
            
            self.conversation_history.append({"role": "assistant", "content": response.content})
            self.conversation_history.append({"role": "user", "content": tool_results})
            
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                system=self._get_system_prompt(),
                tools=self.tools,
                messages=self.conversation_history
            )
        
        final_response = "".join(block.text for block in response.content if hasattr(block, "text"))
        self.conversation_history.append({"role": "assistant", "content": response.content})
        
        return final_response
    
    def reset(self):
        self.conversation_history = []

# ============================================================================
# Custom CSS
# ============================================================================

st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E3A8A;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #6B7280;
        text-align: center;
        margin-bottom: 2rem;
    }
    .api-box {
        background-color: #FEF3C7;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .stTextInput > div > div > input[type="password"] {
        font-family: monospace;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# Session State
# ============================================================================

if "messages" not in st.session_state:
    st.session_state.messages = []
if "language" not in st.session_state:
    st.session_state.language = "es"
if "advisor" not in st.session_state:
    st.session_state.advisor = None
if "api_configured" not in st.session_state:
    st.session_state.api_configured = False

# ============================================================================
# Sidebar
# ============================================================================

with st.sidebar:
    st.markdown("## 🔑 API Configuration")
    
    with st.expander("⚙️ Enter your API Keys", expanded=not st.session_state.api_configured):
        st.markdown("""
        **Required APIs:**
        - [Anthropic API Key](https://console.anthropic.com/) - For Claude AI
        - [O*NET API](https://services.onetcenter.org/) - Free registration
        """)
        
        anthropic_key = st.text_input("Anthropic API Key", type="password", key="anthropic_key")
        onet_user = st.text_input("O*NET Username", key="onet_user")
        onet_pass = st.text_input("O*NET Password", type="password", key="onet_pass")
        
        if st.button("🚀 Connect", use_container_width=True):
            if anthropic_key and onet_user and onet_pass:
                try:
                    st.session_state.advisor = CareerAdvisor(anthropic_key, onet_user, onet_pass)
                    st.session_state.api_configured = True
                    st.success("✅ Connected!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Connection error: {e}")
            else:
                st.warning("Please fill in all API credentials")
    
    st.markdown("---")
    
    st.markdown("## ⚙️ Settings")
    language = st.selectbox(
        "Idioma / Language",
        options=["es", "en"],
        format_func=lambda x: "🇪🇸 Español" if x == "es" else "🇺🇸 English",
        index=0 if st.session_state.language == "es" else 1
    )
    if language != st.session_state.language:
        st.session_state.language = language
        if st.session_state.advisor:
            st.session_state.advisor.language = language
    
    st.markdown("---")
    
    st.markdown("## 🛤️ Career Pathways" if language == "en" else "## 🛤️ Caminos de Carrera")
    
    for key, pathway in CAREER_PATHWAYS.items():
        name = pathway.get("name" if language == "en" else "name_es")
        with st.expander(f"📂 {name}"):
            for path in pathway["paths"]:
                st.markdown(f"**{path['from']}**")
                st.markdown(f"→ {' → '.join(path['to'])}")
                st.caption(f"Skills: {', '.join(path['skills_to_develop'][:3])}")
                st.markdown("---")
    
    st.markdown("---")
    
    if st.button("🔄 New Conversation" if language == "en" else "🔄 Nueva Conversación", use_container_width=True):
        if st.session_state.advisor:
            st.session_state.advisor.reset()
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    st.caption("Powered by [Claude](https://www.anthropic.com/) + [O*NET](https://www.onetonline.org/)")
    st.caption("Built by [Business Cyborgs](https://businesscyborgs.com)")

# ============================================================================
# Main Content
# ============================================================================

st.markdown('<p class="main-header">🎯 O*NET Career Advisor</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="sub-header">Tu asesor de carrera bilingüe powered by AI</p>' 
    if st.session_state.language == "es" 
    else '<p class="sub-header">Your bilingual AI-powered career advisor</p>',
    unsafe_allow_html=True
)

# API Key Warning
if not st.session_state.api_configured:
    st.warning(
        "👈 **Configure your API keys** in the sidebar to start chatting." 
        if st.session_state.language == "en" 
        else "👈 **Configura tus API keys** en la barra lateral para comenzar."
    )
    
    st.markdown("""
    ### 📋 How to get your API keys:
    
    1. **Anthropic API Key** (for Claude AI)
       - Go to [console.anthropic.com](https://console.anthropic.com/)
       - Create an account and generate an API key
       
    2. **O*NET API Credentials** (free)
       - Go to [services.onetcenter.org](https://services.onetcenter.org/)
       - Register for a free developer account
       - Use your username and password
    """ if st.session_state.language == "en" else """
    ### 📋 Cómo obtener tus API keys:
    
    1. **Anthropic API Key** (para Claude AI)
       - Ve a [console.anthropic.com](https://console.anthropic.com/)
       - Crea una cuenta y genera una API key
       
    2. **Credenciales O*NET API** (gratis)
       - Ve a [services.onetcenter.org](https://services.onetcenter.org/)
       - Regístrate para una cuenta de desarrollador gratuita
       - Usa tu usuario y contraseña
    """)
    st.stop()

# ============================================================================
# Chat Interface
# ============================================================================

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="👤" if message["role"] == "user" else "🤖"):
        st.markdown(message["content"])

# Welcome message
if not st.session_state.messages:
    welcome_es = """
    ¡Hola! 👋 Soy tu asesor de carrera profesional.
    
    Tengo acceso a la base de datos **O*NET** con información detallada sobre más de 1,000 ocupaciones, 
    incluyendo habilidades requeridas, perspectivas laborales y caminos de carrera.
    
    **¿Cómo puedo ayudarte?**
    
    - 🔍 Explorar opciones de carrera basadas en tus habilidades
    - 🎯 Identificar caminos para transicionar a un nuevo campo
    - 📊 Comparar ocupaciones y entender qué habilidades desarrollar
    - 💡 Sugerir alternativas que quizás no habías considerado
    
    **Cuéntame:** ¿En qué trabajas actualmente y qué te gustaría explorar?
    """
    
    welcome_en = """
    Hello! 👋 I'm your professional career advisor.
    
    I have access to the **O*NET** database with detailed information on over 1,000 occupations,
    including required skills, job outlook, and career pathways.
    
    **How can I help you?**
    
    - 🔍 Explore career options based on your skills
    - 🎯 Identify pathways to transition to a new field
    - 📊 Compare occupations and understand skill gaps
    - 💡 Suggest alternatives you might not have considered
    
    **Tell me:** What do you currently do, and what would you like to explore?
    """
    
    with st.chat_message("assistant", avatar="🤖"):
        st.markdown(welcome_es if st.session_state.language == "es" else welcome_en)

# Chat input
placeholder = "Escribe tu mensaje aquí..." if st.session_state.language == "es" else "Type your message here..."

if prompt := st.chat_input(placeholder):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)
    
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("🔍 Searching O*NET..." if st.session_state.language == "en" else "🔍 Buscando en O*NET..."):
            try:
                response = st.session_state.advisor.chat(prompt)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                error_msg = f"Error: {str(e)}"
                st.error(error_msg)

# Quick Actions
if not st.session_state.messages:
    st.markdown("---")
    st.markdown("### 💬 Quick Start" if st.session_state.language == "en" else "### 💬 Preguntas sugeridas")
    
    cols = st.columns(2)
    
    suggestions_es = [
        "Soy contador y quiero transicionar a tecnología",
        "¿Qué habilidades necesito para ser Data Analyst?",
        "Compara Product Manager vs Project Manager",
        "¿Cuáles son las ocupaciones mejor pagadas en tech?"
    ]
    
    suggestions_en = [
        "I'm an accountant and want to transition to tech",
        "What skills do I need to become a Data Analyst?",
        "Compare Product Manager vs Project Manager",
        "What are the highest paying tech occupations?"
    ]
    
    suggestions = suggestions_es if st.session_state.language == "es" else suggestions_en
    
    for i, suggestion in enumerate(suggestions):
        col = cols[i % 2]
        if col.button(f"📝 {suggestion}", key=f"suggest_{i}", use_container_width=True):
            st.session_state.messages.append({"role": "user", "content": suggestion})
            st.rerun()

# ============================================================================
# Footer
# ============================================================================

st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #9CA3AF; font-size: 0.8rem;">
        Built with ❤️ by <a href="https://businesscyborgs.com">Business Cyborgs</a> | 
        <a href="https://docs.anthropic.com/">Anthropic Docs</a> | 
        <a href="https://www.onetonline.org/">O*NET Online</a> |
        <a href="https://github.com/businesscyborgs/onet-career-advisor">GitHub</a>
    </div>
    """,
    unsafe_allow_html=True
)
