import os
import json
import pyautogui
import re

# TTS Import
from voice.tts import speak

from llm_adapters.gemini_adapter import GeminiAdapter
from brain.brain_controller import BrainController
from brain.prompt_builder import build_prompt

# Memory system - try embedding store first, fallback to old store
try:
    from brain.embedding_memory_store import EmbeddingMemoryStore as MemoryStore
    from brain.embedding_memory_retriever import EmbeddingMemoryRetriever as MemoryRetriever
    USING_EMBEDDINGS = True
except ImportError:
    from brain.memory_store import MemoryStore
    from brain.memory_retriever import MemoryRetriever
    USING_EMBEDDINGS = False

from brain.memory_consent import MemoryConsent
from brain.task_manager import TaskManager
from brain.time_parser import parse_reminder
from brain.file_agent import FileAgent
from brain.document_store import DocumentStore

from sentri_core.intent_router import IntentRouter
from sentri_core.tool_registry import ToolRegistry

# Tool Imports
from tools.pdf_tool import PDFTool
from tools.app_tool import AppTool
from tools.file_tool import FileTool
from tools.file_open_tool import FileOpenTool
from tools.screen_explain_tool import ScreenExplainTool 
from tools.ui_vision_tool import UIVisionTool
from tools.mouse_tool import MouseTool, click_at, close_window, minimize_window, maximize_window, type_text, press_enter, press_escape, scroll_down, scroll_up
from tools.app_launcher import open_app
from tools.vision_agent import VisionAgent    
from tools.news_tool import NewsTool
from tools.web_search_tool import WebSearchTool

# ------------------------------------------------
# HELPER FUNCTIONS
# ------------------------------------------------

def is_screen_query(text: str) -> bool:
    """Check if the user is asking to explain what is on their screen, sir."""
    triggers = [
        "what's this",
        "whats this",
        "explain this",
        "what am i looking at",
        "what is this",
        "explain screen"
    ]

    text = text.lower()
    return any(trigger in text for trigger in triggers)


class SentriController:
    """
    Main orchestrator for Sentri.
    Handles reminders, file awareness, memory system, tools, and chat.
    """

    def __init__(self):
        self.api_key = None
        self.llm = None

        # Core systems
        self.intent_router = IntentRouter()
        self.memory_store = MemoryStore()
        self.memory_consent = MemoryConsent()
        self.tool_registry = None
        
        # Document memory system
        self.document_store = DocumentStore()

        # Brain
        self.brain = BrainController(
            intent_router=self.intent_router,
            memory_store=self.memory_store
        )

        # File awareness
        self.file_agent = FileAgent()

        # Reminder system
        self.task_manager = TaskManager()
        self.reminder_callback = None

        # Initialize core functional tools
        self.screen_tool = None 
        self.ui_vision_tool = None
        self.mouse_tool = MouseTool()
        
        self.news_tool = None
        self.web_search_tool = None
        
        # Browser reference for routing
        self.browser = None

        # New Vision Agent placeholder
        self.vision_agent = None

        # Start background checker with the trigger function
        self.task_manager.start_background_checker(self._trigger_reminder)
        
        # Log which memory system is active
        if USING_EMBEDDINGS:
            print("✨ Using embedding-based memory system")
        else:
            print("⚠️  Using legacy keyword-based memory (install sentence-transformers for embeddings)")

    def _trigger_reminder(self, reminder_text):
        """
        Called by TaskManager when a reminder is due, sir.
        """
        msg = f"⏰ Reminder: {reminder_text}"
        print(msg)
        speak(msg) # Speak the reminder when it triggers
        return msg

    # ------------------------------------------------
    # LLM SETUP & TOOL REGISTRATION
    # ------------------------------------------------

    def set_api_key(self, key: str):
        """Configure the LLM adapter and register available tools, sir."""
        self.api_key = key
        self.llm = GeminiAdapter(api_key=key)

        # Initialize vision agent with LLM
        self.vision_agent = VisionAgent(self.llm)

        # Initialize tool registry with LLM
        self.tool_registry = ToolRegistry(self.llm)

        # Register NewsTool
        self.tool_registry.register_tool("news", NewsTool())
        self.news_tool = self.tool_registry.get_tool("news")

        # Register WebSearchTool
        self.tool_registry.register_tool("web_search", WebSearchTool())
        self.web_search_tool = self.tool_registry.get_tool("web_search")

        # Initialize vision and screen tools with the LLM adapter
        self.screen_tool = ScreenExplainTool(self.llm)
        self.ui_vision_tool = UIVisionTool(self.llm)

        # Register other tools in the registry
        pdf_tool = PDFTool(self.file_agent, self.llm, self.document_store)
        self.tool_registry.register_tool("pdf_summarizer", pdf_tool)

        app_tool = AppTool()
        self.tool_registry.register_tool("open_app", app_tool)

        file_tool = FileTool(self.file_agent)
        self.tool_registry.register_tool("file_search", file_tool)

        file_open_tool = FileOpenTool(self.file_agent)
        self.tool_registry.register_tool("open_file", file_open_tool)

        # Vision and interaction tools
        self.tool_registry.register_tool("screen_explain", self.screen_tool)
        self.tool_registry.register_tool("ui_vision", self.ui_vision_tool)
        self.tool_registry.register_tool("mouse_tool", self.mouse_tool)

    def execute_tool(self, intent: str, user_input: str):
        tool = self.tool_registry.get_tool(intent)
        if tool:
            return tool.execute(user_input)
        return "⚠️ Tool execution failed: Tool not found, sir."

    def handle_file_query(self, text: str):
        keywords = ["find", "search", "locate", "where"]
        if any(word in text for word in keywords):
            words = text.split()
            filename = words[-1]
            results = self.file_agent.search_file(filename)
            if results:
                reply = "📂 I found these files, sir:\n\n"
                for r in results[:10]:
                    reply += f"• {r}\n"
                return reply
            return f"I'm sorry, sir. I couldn't find anything matching '{filename}'."
        return None

    # ------------------------------------------------
    # MAIN INPUT PIPELINE
    # ------------------------------------------------

    def generate_reply(self, user_input: str):
        """
        Generates a response and speaks it aloud, sir.
        """
        response = self._get_raw_response(user_input)
        
        # Clean response of metadata tags before speaking if necessary
        # e.g., removing [STATE:news]
        speak_text = re.sub(r"\[.*?\]", "", response).strip()
        
        speak(speak_text)
        return response

    def _get_raw_response(self, user_input: str):
        """Internal logic to determine the string response, sir."""
        if not self.llm:
            return "⚠️ API key not configured, sir."

        lower = user_input.lower().strip()

        # 1️⃣ Research mode (Multi-query search)
        if lower.startswith("research") and self.web_search_tool:
            topic = user_input.replace("research", "").strip()
            
            queries = [
                topic,
                f"{topic} specs",
                f"{topic} release date",
                f"{topic} price",
            ]

            all_results = ""
            for q in queries:
                results = self.web_search_tool.search(q)
                all_results += f"\nSearch for: {q}\n{results}\n"

            research_prompt = f"Write a short research summary about: {topic}\n\nUse the information below:\n{all_results}\n\nInclude:\n- overview\n- specs\n- price (if known)\n- release timeline"
            return self.llm.generate(research_prompt)

        # 2️⃣ Smart Web Search Routing
        web_keywords = ["price", "cost", "how much", "cheapest", "flight", "train", "ticket", "latest", "news", "specs"]
        if any(word in lower for word in web_keywords) and self.web_search_tool:
            results = self.web_search_tool.search(user_input)
            summary_prompt = f"Answer the user's question using the search results.\n\nUser question:\n{user_input}\n\nSearch results:\n{results}\n\nIf the question is about flights or tickets:\n- give an estimated price range\n- mention airlines if possible\n\nKeep the answer short."
            return self.llm.generate(summary_prompt)

        # News Tool Logic
        if "news" in lower and "search" not in lower:
            if self.news_tool:
                headlines = self.news_tool.get_top_news()
                response = "📰 Today's News, sir:\n\n"
                for h in headlines:
                    response += f"• {h['title']}\n"
                return "[STATE:news]\n" + response

        # -------- WINDOW MANAGEMENT ROUTING -------------
        if "close window" in lower:
            close_window()
            return "Closing the current window, sir."

        if "minimize window" in lower:
            minimize_window()
            return "Minimizing the window, sir."

        if "maximize window" in lower:
            maximize_window()
            return "Maximizing the window, sir."

        # -------- TYPING & KEYBOARD ROUTING -------------
        if lower.startswith("type "):
            text = user_input[5:]
            type_text(text)
            return f"Typing: {text}"
        
        if "press enter" in lower:
            press_enter(); return "Pressed enter."
        
        if "press escape" in lower:
            press_escape(); return "Pressed escape."
        
        if "scroll down" in lower:
            scroll_down(); return "Scrolling down."
        
        if "scroll up" in lower:
            scroll_up(); return "Scrolling up."
        
        # -------- BROWSER & SEARCH ROUTING --------------
        if lower.startswith("open "):
            site = user_input.replace("open", "").strip()
            if "." in site or site.startswith("http"):
                if hasattr(self, "browser") and self.browser:
                    self.browser.open_url(site)
                    return f"Opening {site} in browser, sir."
            return open_app(site)

        if lower.startswith("search "):
            query = user_input.replace("search", "").strip()
            if hasattr(self, "browser") and self.browser:
                self.browser.search(query)
                return f"Searching for {query}, sir."
            elif self.web_search_tool:
                results = self.web_search_tool.search(query)
                return self.llm.generate(f"Summarize these search results for '{query}': {results}")

        # -------- VISION/CLICK ROUTING ------------------
        if "click" in lower:
            if self.vision_agent:
                try:
                    result = self.vision_agent.analyze_screen(user_input)
                    match = re.search(r"\{.*\}", result, re.DOTALL)
                    if match:
                        data = json.loads(match.group())
                        x, y = data.get("x"), data.get("y")
                        if x is not None and y is not None:
                            click_at(x, y)
                            return f"I clicked the {data.get('element', 'element')}, sir."
                except Exception:
                    pass
            description = lower.replace("click", "").strip()
            return f"Attempting to click {description}, sir."

        # -------- TOOL & COMMAND ROUTING ----------------
        if is_screen_query(lower):
            tool = self.tool_registry.get_tool("screen_explain")
            if tool: return tool.run()

        if any(lower.startswith(x) for x in ["find ", "locate "]):
            tool = self.tool_registry.get_tool("file_search")
            if tool: return tool.run(user_input)

        if lower.startswith("summarize"):
            tool = self.tool_registry.get_tool("pdf_summarizer")
            if tool: return tool.run(user_input)

        # -------- FILE SYSTEM / REMINDERS / INTENT --------
        reminder = parse_reminder(user_input)
        if reminder:
            task_text, delay = reminder
            self.task_manager.create_task(task_text, delay)
            return f"⏰ Reminder set for '{task_text}' in {delay} seconds, sir."

        intent = self.intent_router.detect_intent(user_input)

        if intent == "identity":
            return "I have updated my records regarding your identity, sir."

        # -------- FINAL LLM GENERATION ----------------
        if intent != "chat":
            tool_result = self.execute_tool(intent, user_input)
            enriched_prompt = self.brain.process_tool_input(user_input, tool_result)
            return self.llm.generate(enriched_prompt)

        doc_results = self.document_store.search(user_input, top_k=2)
        if doc_results:
            context = "\n\n".join([r["text"] for r in doc_results])
            prompt = f"Context:\n{context}\n\nQuestion: {user_input}"
            return self.llm.generate(prompt)

        context = self.brain.process_input(user_input)
        enriched_prompt = build_prompt(user_input, *context)
        return self.llm.generate(enriched_prompt)