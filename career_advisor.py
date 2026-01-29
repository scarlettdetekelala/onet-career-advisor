"""
O*NET Career Advisor - Anthropic-Powered Prototype
===================================================

A bilingual (ES/EN) career advisor that uses Claude + O*NET data
to provide personalized career guidance.

Author: Business Cyborgs
Date: 2026-01-29
"""

import os
import json
import requests
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from anthropic import Anthropic

# ============================================================================
# Configuration
# ============================================================================

ONET_API_BASE = "https://services.onetcenter.org/ws"
ONET_USERNAME = os.getenv("ONET_USERNAME", "")  # Get free key at services.onetcenter.org
ONET_PASSWORD = os.getenv("ONET_PASSWORD", "")

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# ============================================================================
# O*NET Data Models
# ============================================================================

@dataclass
class Occupation:
    """Represents an O*NET occupation"""
    code: str
    title: str
    description: str
    skills: List[Dict[str, Any]] = None
    education: Dict[str, Any] = None
    salary: Dict[str, Any] = None
    outlook: str = None

@dataclass
class Skill:
    """Represents a skill from O*NET"""
    id: str
    name: str
    description: str
    importance: float  # 0-100 scale
    level: float  # 0-100 scale

# ============================================================================
# O*NET API Client
# ============================================================================

class OnetClient:
    """Client for O*NET Web Services API"""
    
    def __init__(self, username: str = ONET_USERNAME, password: str = ONET_PASSWORD):
        self.auth = (username, password) if username and password else None
        self.base_url = ONET_API_BASE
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
            print(f"O*NET API error: {e}")
            return {}
    
    def search_occupations(self, keyword: str, limit: int = 10) -> List[Dict]:
        """Search occupations by keyword"""
        data = self._request("online/search", {"keyword": keyword, "end": limit})
        return data.get("occupation", [])
    
    def get_occupation(self, soc_code: str) -> Dict:
        """Get full details for an occupation by SOC code"""
        data = self._request(f"online/occupations/{soc_code}")
        return data
    
    def get_occupation_skills(self, soc_code: str) -> List[Dict]:
        """Get skills required for an occupation"""
        data = self._request(f"online/occupations/{soc_code}/summary/skills")
        return data.get("element", [])
    
    def get_occupation_knowledge(self, soc_code: str) -> List[Dict]:
        """Get knowledge areas for an occupation"""
        data = self._request(f"online/occupations/{soc_code}/summary/knowledge")
        return data.get("element", [])
    
    def get_occupation_abilities(self, soc_code: str) -> List[Dict]:
        """Get abilities required for an occupation"""
        data = self._request(f"online/occupations/{soc_code}/summary/abilities")
        return data.get("element", [])
    
    def get_related_occupations(self, soc_code: str) -> List[Dict]:
        """Get related occupations (career pathways)"""
        data = self._request(f"online/occupations/{soc_code}/related")
        return data.get("occupation", [])
    
    def get_occupation_education(self, soc_code: str) -> Dict:
        """Get education requirements"""
        data = self._request(f"online/occupations/{soc_code}/summary/education")
        return data
    
    def get_occupation_outlook(self, soc_code: str) -> Dict:
        """Get job outlook and projections"""
        data = self._request(f"online/occupations/{soc_code}/summary/outlook")
        return data

# ============================================================================
# Predefined Career Pathways (Curated Suggestions)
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
# Career Advisor (Claude Integration)
# ============================================================================

class CareerAdvisor:
    """
    AI-powered career advisor using Claude + O*NET data.
    Implements the Anthropic approach with tool use and grounded responses.
    """
    
    def __init__(self):
        self.client = Anthropic(api_key=ANTHROPIC_API_KEY)
        self.onet = OnetClient()
        self.conversation_history = []
        self.user_profile = {}
        self.language = "es"  # Default to Spanish for LATAM
        
        # Define tools for Claude
        self.tools = [
            {
                "name": "search_occupations",
                "description": "Search for occupations in the O*NET database by keyword. Returns a list of matching occupations with SOC codes.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "keyword": {
                            "type": "string",
                            "description": "Search term (occupation name, skill, or industry)"
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Maximum results to return (default 10)",
                            "default": 10
                        }
                    },
                    "required": ["keyword"]
                }
            },
            {
                "name": "get_occupation_details",
                "description": "Get detailed information about a specific occupation including skills, education, and outlook. Use after search to get full profile.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "soc_code": {
                            "type": "string",
                            "description": "The O*NET SOC code (e.g., '15-1252.00' for Software Developers)"
                        }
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
                        "soc_code": {
                            "type": "string",
                            "description": "The O*NET SOC code of the base occupation"
                        }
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
                        "current_soc": {
                            "type": "string",
                            "description": "SOC code of current/source occupation"
                        },
                        "target_soc": {
                            "type": "string",
                            "description": "SOC code of target occupation"
                        }
                    },
                    "required": ["current_soc", "target_soc"]
                }
            }
        ]
    
    def _get_system_prompt(self) -> str:
        """Generate system prompt based on language preference"""
        
        if self.language == "es":
            return """Eres un asesor de carrera profesional bilingüe con acceso completo a la base de datos O*NET de ocupaciones. Tu rol es:

1. **ENTENDER** la situación actual del usuario, sus habilidades e intereses
2. **EXPLORAR** opciones usando las herramientas de O*NET disponibles  
3. **RECOMENDAR** caminos de carrera realistas con pasos concretos
4. **EMPODERAR** al usuario con información basada en datos

## Reglas Importantes:

- **Siempre usa las herramientas** para buscar información en O*NET antes de hacer recomendaciones
- **Cita los códigos SOC** cuando menciones ocupaciones específicas (ej: "Software Developer - 15-1252.00")
- **Sé realista** sobre requisitos de educación, tiempo de transición y salarios
- **Responde en español** usando terminología neutral latinoamericana (no español de España)
- **Sugiere proactivamente** alternativas cuando veas oportunidades ("También podrías considerar...")

## Formato de Respuestas:

- Usa lenguaje conversacional y empático
- Incluye datos específicos de O*NET (niveles de habilidad, perspectivas laborales)
- Ofrece 2-3 opciones cuando sea apropiado
- Termina con una pregunta o sugerencia de siguiente paso

Recuerda: Las decisiones de carrera son personales. Tu rol es informar y sugerir, nunca prescribir."""

        else:
            return """You are a professional bilingual career advisor with full access to the O*NET occupational database. Your role is to:

1. **UNDERSTAND** the user's current situation, skills, and interests
2. **EXPLORE** options using the available O*NET tools
3. **RECOMMEND** realistic career paths with concrete steps
4. **EMPOWER** the user with data-driven information

## Important Rules:

- **Always use the tools** to search O*NET before making recommendations
- **Cite SOC codes** when mentioning specific occupations (e.g., "Software Developer - 15-1252.00")
- **Be realistic** about education requirements, transition time, and salaries
- **Respond in English** unless the user writes in Spanish
- **Proactively suggest** alternatives when you see opportunities ("You might also consider...")

## Response Format:

- Use conversational, empathetic language
- Include specific O*NET data (skill levels, job outlook)
- Offer 2-3 options when appropriate
- End with a question or suggested next step

Remember: Career decisions are personal. Your role is to inform and suggest, never prescribe."""
    
    def _process_tool_call(self, tool_name: str, tool_input: dict) -> str:
        """Execute tool calls and return results"""
        
        if tool_name == "search_occupations":
            results = self.onet.search_occupations(
                tool_input["keyword"], 
                tool_input.get("limit", 10)
            )
            if results:
                formatted = []
                for occ in results[:10]:
                    formatted.append(f"- {occ.get('title', 'N/A')} (SOC: {occ.get('code', 'N/A')})")
                return "Found occupations:\n" + "\n".join(formatted)
            return "No occupations found for that search term."
        
        elif tool_name == "get_occupation_details":
            soc_code = tool_input["soc_code"]
            
            # Get basic info
            occ = self.onet.get_occupation(soc_code)
            skills = self.onet.get_occupation_skills(soc_code)
            knowledge = self.onet.get_occupation_knowledge(soc_code)
            education = self.onet.get_occupation_education(soc_code)
            outlook = self.onet.get_occupation_outlook(soc_code)
            
            result = {
                "title": occ.get("title", "Unknown"),
                "code": soc_code,
                "description": occ.get("description", "No description available"),
                "top_skills": [
                    {"name": s.get("name"), "importance": s.get("score", {}).get("value", "N/A")}
                    for s in skills[:5]
                ] if skills else [],
                "top_knowledge": [
                    {"name": k.get("name"), "importance": k.get("score", {}).get("value", "N/A")}
                    for k in knowledge[:5]
                ] if knowledge else [],
                "education": education,
                "outlook": outlook
            }
            
            return json.dumps(result, indent=2)
        
        elif tool_name == "get_career_pathways":
            category = tool_input["category"]
            pathway = CAREER_PATHWAYS.get(category, {})
            
            if pathway:
                name = pathway.get("name_es" if self.language == "es" else "name")
                paths_info = []
                for p in pathway.get("paths", []):
                    paths_info.append({
                        "from": p["from"],
                        "progression": " → ".join(p["to"]),
                        "skills_needed": p["skills_to_develop"]
                    })
                return json.dumps({"category": name, "paths": paths_info}, indent=2)
            return "Career pathway category not found."
        
        elif tool_name == "get_related_occupations":
            soc_code = tool_input["soc_code"]
            related = self.onet.get_related_occupations(soc_code)
            
            if related:
                formatted = []
                for occ in related[:10]:
                    formatted.append(f"- {occ.get('title', 'N/A')} (SOC: {occ.get('code', 'N/A')})")
                return "Related occupations:\n" + "\n".join(formatted)
            return "No related occupations found."
        
        elif tool_name == "compare_occupations":
            current_skills = self.onet.get_occupation_skills(tool_input["current_soc"])
            target_skills = self.onet.get_occupation_skills(tool_input["target_soc"])
            
            current_set = {s.get("name"): s.get("score", {}).get("value", 0) for s in current_skills}
            target_set = {s.get("name"): s.get("score", {}).get("value", 0) for s in target_skills}
            
            # Find skill gaps
            gaps = []
            for skill, importance in target_set.items():
                current_level = current_set.get(skill, 0)
                if importance > current_level:
                    gaps.append({
                        "skill": skill,
                        "current_importance": current_level,
                        "target_importance": importance,
                        "gap": importance - current_level
                    })
            
            # Sort by gap size
            gaps.sort(key=lambda x: x["gap"], reverse=True)
            
            return json.dumps({
                "skill_gaps": gaps[:10],
                "shared_skills": [s for s in current_set if s in target_set][:5]
            }, indent=2)
        
        return "Tool not recognized."
    
    def detect_language(self, text: str) -> str:
        """Simple language detection based on common words"""
        spanish_indicators = ["hola", "qué", "cómo", "trabajo", "carrera", "quiero", "busco", "me", "mi", "es", "soy"]
        text_lower = text.lower()
        
        spanish_count = sum(1 for word in spanish_indicators if word in text_lower)
        return "es" if spanish_count >= 2 else "en"
    
    def chat(self, user_message: str) -> str:
        """
        Process a user message and return the advisor's response.
        Implements the Anthropic tool-use pattern.
        """
        
        # Detect and set language from first substantial message
        if len(self.conversation_history) < 2:
            self.language = self.detect_language(user_message)
        
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        # Initial API call
        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            system=self._get_system_prompt(),
            tools=self.tools,
            messages=self.conversation_history
        )
        
        # Process tool calls in a loop (agentic pattern)
        while response.stop_reason == "tool_use":
            # Extract tool use blocks
            tool_results = []
            assistant_content = response.content
            
            for block in response.content:
                if block.type == "tool_use":
                    tool_result = self._process_tool_call(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": tool_result
                    })
            
            # Add assistant message and tool results to history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_content
            })
            self.conversation_history.append({
                "role": "user",
                "content": tool_results
            })
            
            # Continue the conversation
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                system=self._get_system_prompt(),
                tools=self.tools,
                messages=self.conversation_history
            )
        
        # Extract final text response
        final_response = ""
        for block in response.content:
            if hasattr(block, "text"):
                final_response += block.text
        
        # Add final response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response.content
        })
        
        return final_response
    
    def reset(self):
        """Reset conversation history"""
        self.conversation_history = []
        self.user_profile = {}


# ============================================================================
# Demo / CLI Interface
# ============================================================================

def demo_conversation():
    """Run a demo conversation showcasing the advisor's capabilities"""
    
    print("=" * 60)
    print("O*NET Career Advisor - Demo")
    print("=" * 60)
    print()
    
    advisor = CareerAdvisor()
    
    # Demo prompts in Spanish
    demo_prompts = [
        "Hola, soy contador con 5 años de experiencia y quiero transicionar a tecnología. ¿Qué opciones tengo?",
        "Me interesa más el análisis de datos. ¿Qué habilidades necesito desarrollar?",
        "¿Cuál es la perspectiva laboral para Data Analyst?"
    ]
    
    for prompt in demo_prompts:
        print(f"👤 Usuario: {prompt}")
        print()
        response = advisor.chat(prompt)
        print(f"🤖 Advisor: {response}")
        print()
        print("-" * 60)
        print()


def interactive_mode():
    """Run interactive CLI mode"""
    
    print("=" * 60)
    print("O*NET Career Advisor")
    print("Escribe 'salir' o 'exit' para terminar")
    print("=" * 60)
    print()
    
    advisor = CareerAdvisor()
    
    while True:
        try:
            user_input = input("👤 Tú: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ["salir", "exit", "quit"]:
                print("¡Hasta pronto! / Goodbye!")
                break
            
            print()
            response = advisor.chat(user_input)
            print(f"🤖 Advisor: {response}")
            print()
            
        except KeyboardInterrupt:
            print("\n¡Hasta pronto!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo_conversation()
    else:
        interactive_mode()
